# RG DS Plus hardware base audit

Inspected November 15, 2026. Source inspection only; neither downloaded tree has been built or run on this unit.

## Recommendation

Start from current upstream ROCKNIX for the first development image, then port ButterflyOS features deliberately. Keep the Flip tree separate. Use BananaLinux as a reference for dual-screen rendering, touchscreen handling, emulator launch and power management rather than replacing our whole system architecture.

## Pinned research checkouts

- ROCKNIX: https://github.com/ROCKNIX/distribution at `4fc79d7c6fec6629f1d49a844aaba63f57a7c797`.
- BananaLinux: https://github.com/JorreFog/BananaLinux at `c5dc6638ca20c79c7b0b22a12570d14f03011f6f`.
- Local checkouts are under `../research/` relative to this repository.

## Evidence

ROCKNIX already includes:

- `projects/ROCKNIX/devices/RK3566/linux/dts/rockchip/rk3568-anbernic-rg-ds-plus.dts`, with a shared RG DS device-tree include.
- An explicit Plus entry in `projects/ROCKNIX/config.xml` under RK3566. The build family name does not mean the device is an RK3566; this unit reports RK3568.
- Plus-specific InputPlumber mapping, ALSA UCM and WirePlumber audio configuration.
- Dual-screen Sway window rules in `111-sway-init`, including touchscreen routing. The menu normally powers the second screen off; a two-screen ButterflyOS menu will need additional work.
- A regulator compatibility patch for the Plus's STI8070A CPU supply.

BananaLinux uses Buildroot, BusyBox init and its own menu/daemon. Its Plus defconfig imports ROCKNIX hardware support, but this is not the same system architecture as ButterflyOS. Its `board/rgds/ROCKNIX` file pins hardware support to `7af4b5bcf33a762216b4c2a23fa058f1afdade56`. Useful areas include `system/bananad`, the sleep tests, `run-bananads`, and board kernel patches. The top-level license is MIT; individual imported components retain their own licenses.

## Items requiring review before a hardware build

- The checked-out ROCKNIX Plus DTS sets maximum charge current to 10,000,000 microamps and explicitly questions that inherited value. Review upstream PR #3539 and vendor charging configuration before selecting a charging policy. Do not copy a value without reviewing the driver and board evidence.
- Stock is vendor Linux 6.1.141; mainline graphics, touch, audio and suspend need qualification on this unit.
- Stock NNDDSS is not assumed redistributable. Select DS emulator packages after reviewing their licenses and dual-display integration.
- Keep bootloader and recovery procedures device-specific; do not reuse the Flip installer.

## Stock baseline and recovery decision

Platinum, Black 2, Mario Kart DS and New Super Mario Bros. completed gameplay checks without user-reported issues. Picross passed a functional touch check. A short lid-close test resumed successfully; extended stock sleep testing was deferred at the user's request.

Two full-card backup images were retained outside the repository, but independent card reads produced differing checksums. They are not qualified recovery backups. The user elected to proceed relying on the manufacturer's published stock image instead of spending more time diagnosing the backup. The official firmware listing includes RG DS Plus stock firmware:

https://win.anbernic.com/download_data/

No SD card has been flashed as part of this audit, and the Flip source has not been modified.

## Next milestone

Prepare a minimal RG DS Plus development image from the pinned ROCKNIX base. Establish boot, controls, displays, touch, audio and networking before importing the ButterflyOS theme and tools. Keep hardware bring-up changes separate from frontend changes so failures can be traced.
