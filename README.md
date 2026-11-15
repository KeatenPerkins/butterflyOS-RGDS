# ButterflyOS for Anbernic RG DS Plus

Private development repository for a dedicated RG DS Plus port of ButterflyOS.

Status: planning and stock-hardware inventory. No bootable ButterflyOS image is published for this device yet.

The Miyoo Flip project remains independent at https://github.com/KeatenPerkins/butterflyOS. This repository uses its own `main` branch, device configuration, build artifacts and eventual release/update channel. Never install a Flip image on the RG DS Plus.

## Initial approach

1. Preserve the stock card and verify the stock recovery path before flashing.
2. Audit current upstream ROCKNIX RG DS Plus support and device-specific fixes.
3. Establish a working upstream baseline on a separate development card.
4. Add ButterflyOS UI and tools in small, reviewable changes.
5. Validate both displays, touch, controls, audio, wireless, charging, storage and suspend.
6. Test Blink and Bslap interoperability with a Flip using qualified matching software.

See [the development plan](docs/DEVELOPMENT_PLAN.md). Local device backups, user saves, firmware images and captures stay outside Git.
