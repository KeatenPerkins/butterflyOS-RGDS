# SuperDrastic integration and testing

The next local image makes **SuperDrastic the default Nintendo DS emulator** at the user's request. Ordinary **DraStic remains available** in advanced emulator settings. Existing explicit per-system or per-game emulator choices still take priority.

SuperDrastic is an MIT-licensed companion to the existing proprietary Linux DraStic emulator, not a replacement emulator. It provides direct dual-screen output and a larger touch menu with Resume, Save, Load, Quick Settings, DraStic Menu, and Quit. The M button opens that menu. Its initial appearance is upstream's theme; ButterflyOS styling comes after functionality passes.

Source: [JorreFog/SuperDrastic](https://github.com/JorreFog/SuperDrastic/tree/87e45514695da0839aaa8d77d73a0aa73f1a2428). The pinned revision matches the backend studied in BananaOS. The package fetches and verifies its source archive during the build.

## Saves and states

The default launcher uses `/storage/.config/superdrastic/drastic/`:

- Standard support files, bundled replacement BIOS files, and microphone data come from the installed DraStic package. Existing files are retained.
- `config/` initially copies the current DraStic controls, or the shipped defaults.
- `backup/` links to `/storage/roms/nds`, the ordinary DraStic in-game save directory. Both launchers use the same DraStic binary and save format, so existing in-game saves remain available.
- `savestates/` holds SuperDrastic's separate state slots. Ordinary DraStic's numbered states are not imported or overwritten.

Earlier private test saves under `/storage/.config/superdrastic-test/` are left untouched and are not automatically merged. An existing real `backup/` directory in the new production profile is preserved and causes the launcher to stop rather than silently replacing it with a link.

Logs are under `/storage/.config/superdrastic/logs/`. The launcher switches virtual terminals so Sway releases the display; the upstream runner restores the previous terminal after exit. Plain-DraStic fallback is disabled so an integration failure stays visible. Existing OS lid/power handling remains responsible for sleep; SuperDrastic's own lid/home handlers and clock/audio-rate adjustments stay disabled for now.

## Qualification checklist

1. Launch a test game; confirm both screens, audio, buttons, and accurate lower-screen touch.
2. Press M; confirm the large menu appears, navigation works, and Resume returns cleanly.
3. Test a shared in-game save, private state save/load, and relaunch persistence.
4. Quit from the menu and confirm the frontend and lower-screen touch return.
5. Test lid sleep/resume, charger insertion/removal, and repeated launches.
6. Return to ordinary DraStic and verify its controls, touch, and original saves remain intact.

A package build is not hardware qualification. Save/load persistence and lid sleep/resume still need qualification in the rebuilt image.

## Build verification

The pinned library cross-built successfully for AArch64 on 2026-11-17, with its runner, shaders, licenses, and launcher installed into the package. Shell syntax and the optional emulator entry were checked; repeated configuration preserves the DraStic default and does not duplicate the entry. Hardware qualification is pending the next local image. Build log: `../builds/superdrastic-package.log`.

### First-launch asset correction

The first hardware launch initialized DRM successfully but DraStic reported missing `drastic_bios_arm9.bin`; its private system directory was empty. The device's `cp -an source/. existing-directory/` returned success while copying zero files. The launcher now copies absent support files individually and preserves existing files/symlinks. The corrected copy ran on the local test device; private ARM7/ARM9 replacement BIOS files matched the bundled originals, and microphone data was present. Game-launch retesting is pending. This correction is queued after image 20261118T165542Z; normal DraStic was unchanged.

### Returned-menu touch

The user confirmed successful SuperDrastic launch and in-game touch after the asset repair. Returned-menu touch initially failed: tracing showed SDL lost its touch registration after recreating the frontend windows. The single-seat compositor test resolved the failure, with a user-reported short input-registration delay. The production configuration generator now uses seat0 consistently. No SDL library patch is retained. Check ordinary DraStic, repeated exits, and the next fresh image as regressions.

## ButterflyOS controller shortcuts (live test)

The opt-in `DSFLIP_BUTTERFLY_CONTROLS=1` session uses the existing controller
helper and saved external M-button assignment. A local, owner-only Unix datagram
socket sends commands to SuperDrastic's SDL thread. The helper reads the same
InputPlumber virtual gamepad and external controllers used by RetroArch; it does
not open InputPlumber's physical source devices. RetroArch routing is unchanged.

| Shortcut | SuperDrastic action |
| --- | --- |
| M, released alone | Open/close the SuperDrastic menu |
| M + R1 | Save state using DraStic's quick-state control |
| M + L1 | Load state using DraStic's quick-state control |
| M + R2 | Toggle fast-forward |
| M + Start twice | Exit through SuperDrastic's existing exit handler |
| M + Select | Swap DS screens |

The companion normalizes recognized SDL game controllers to the existing DS
button profile and shares the first gamepad identity between built-in and
external controls. It checks for newly connected controllers once per second.
Native unmodified shortcuts are reserved for injected commands to avoid bare
shoulder buttons saving/loading. Touch input is unchanged. Rewind, the FPS
shortcut, and slot-selection shortcuts have no mapping in this first test;
use the SuperDrastic menu for state selection. Ordinary DraStic is unchanged.

The library cross-built successfully and four hotkey tests passed. Live files
and rollback copies are under
`/storage/.config/butterflyos-tests/superdrastic-controls/`. Hardware checks still
needed: built-in and Bluetooth gameplay, assigned M, save/load, FF toggle, exit,
controller disconnect/reconnect, touch and return-to-menu touch. A reboot clears
the library/launcher bind mounts; restore `drastic.cfg.before` when reverting the
test, since the private SuperDrastic profile is updated on launch.
