# RG DS Plus conversion: local UI test image

Build started 2026-11-16 (local time), ID `20261117T033931Z`.
Build completed successfully. Image SHA-256 verification passed.
This is a development image, not a public release.

## Included changes

- ButterflyOS dual-screen home: Games, Favorites, Media, Tools and Settings.
- L1/R1 switch home sections; D-pad and A/B navigate the lower-screen content.
- Settings opens on the lower screen after the carousel transition completes.
- Three-column, two-row game/system grid with highlighted item title, aligned
  navigation hints and a right-side scrollbar.
- RG DS artwork replaces the Flip settings image. Both standard and White themes
  include the new Back arrow and PICO-8 artwork.
- Back tiles have a dedicated label and icon instead of reusing Games artwork.
- Clock, Wi-Fi and battery remain on the top screen while Settings is open.
- The built-in virtual controller is excluded from the controller status icon.
- Both menu screens black/dim during the idle screensaver and wake together.
  This is display rendering, not a new kernel suspend implementation.
- Full-screen lower-display Save State Manager with game title, cover art, launch
  options, three newest states and access to older states. RetroArch only;
  DraStic retains its own state interface.
- ButterflyOS SSH banner and default hostname `butterflyos-rgds` for fresh installs.
- The automatically generated empty PICO-8 Splore launcher is suppressed; user
  cartridges and PICO-8 support are retained.

## Deliberately retained baseline

Menu touch is disabled for this image. Earlier touch/window experiments were
removed from the build recipe; original DraStic touch calibration and seat rules
are retained. Button-launched DraStic worked in the restored live baseline, but
must be checked again on this complete image.

Default ROCKNIX hotkeys remain. Brightness adjustment was accepted in live testing.
The dedicated RG DS Stable/Testing updater, media qualification and DS backend
replacement are plans, not implemented features in this image. Some ROCKNIX
branding and menu wording remain while the conversion proceeds.

## Check after flashing

1. Cold boot, both menu displays, L1/R1 navigation, A/B and Settings transitions.
2. Both themes, Back action, status bar across Settings/submenus and PICO-8 art
   when cartridges are present. No generated empty Splore launcher.
3. Idle blanking/wake on both displays; lid sleep, charging and audio regression.
4. DS launch, placement, touch accuracy, buttons and exit. Do this before longer
   gameplay so emulator display/input regressions are caught early.
5. RetroArch launch/exit and Save State Manager: real save/load, newest ordering,
   More Save States, copy/delete confirmations and game cover/title.
6. External controller connect/disconnect, status icon and built-in fallback.
7. SSH banner and hostname on the fresh card.

## Next conversion stages

1. Qualify this complete image as the reproducible button-operated UI baseline.
2. Resolve DS backend/window/touch ownership as one task, then re-enable lower
   menu touch and drag scrolling without breaking game touch. Evaluate the
   documented SuperDrastic/Banana approach in an isolated optional launcher first.
3. Finish hardware/settings polish: battery artwork choice, SSH password setup,
   remaining visible branding and intentional menu/hotkey choices.
4. Implement device-specific Stable and opt-in Testing update feeds with image
   identity and checksum checks before any public update path is offered.
5. Qualify media playback, then port/qualify other ButterflyOS tools and document
   controls and limitations. Keep the Flip implementation separate.

## First-boot correction found during device testing

The initial rebuilt image contained the themes but userconfig-setup exposed only
Art Book Next in the user theme directory. ES fell back to that theme and removed
the unavailable ThemeSet value. Patch 0008 adds links for both installed ButterflyOS
themes during user setup. Applied the equivalent correction live and captured the
restored ButterflyOS home screen. This fix is in source for the next rebuild;
the `20261117T033931Z` image itself still needs that correction on a fresh flash.
Future image validation must check theme exposure, not only packaged theme files.

## Next rebuild after live touch and grid qualification

User passed menu touch, drag scrolling, pen-launched DS touch/buttons, return to
menu and the requested repeat/reboot checks. The next image enables menu touch
and packages the seat1 menu/game mapping handoff in butterflyos-touch-mode and
butterflyos-run-game. Boot prepares both mappings from the generated compositor
configuration; launch uses the game mapping and exit restores the menu mapping.
The first-boot theme exposure fix is included, with ButterflyOS as the default.
New labeled console tiles and Back tile, plus the bordered L1/Select/Start/R1 top
help strip, are included in standard and White themes. This supersedes earlier
notes describing menu touch as disabled. Validate this integration on a fresh card.

## Local test image — 2026-11-18

Build `20261118T165542Z` completed from runtime commit `990040fc3edcbac6db1feaca71ea30ce58272ee0`.

Image: `source/rocknix/target/ButterflyOS-RGDS-Plus-bringup-20261118T165542Z-Specific.img.gz`

SHA-256: `2ba1a707681eb66af8aada7f9265cd9c5f28529c389c368089952626f5d61b5f`

Artifact checks passed: matching checksums, gzip integrity, identical SYSTEM payloads in the flash image and update package, ButterflyOS/Grid defaults, touch enabled, both themes' help strips, optional SuperDrastic with normal DraStic still default, bundled DraStic support assets, first-boot wizard trigger and executable hook, and installed country/time-zone tables. Report: `../builds/20261118T165542Z/artifact-verification.json` relative to the project workspace's parent directory.

Fresh-device testing remains pending. Priorities:

- Fresh setup appears once; Language → Time Zone (Region/Country/City) → Wi-Fi → Device Name → SSH Password works with touch and buttons.
- Back, Skip All, completion, and restart behavior; manual reopening from Settings.
- Normal menu Grid, first-touch response, text contrast, and both screens' help borders.
- Ordinary DraStic still works; optional SuperDrastic launches, handles both screens/touch, opens its menu, saves/loads privately, quits cleanly, and survives sleep/resume.

The image is local and has not been published or flashed by the build process.

Fresh-flash result: the 20261118T165542Z image booted, but setup did not auto-open because the early userconfig service did not initialize the device identity used to find its first-boot hook. The dispatcher correction was tested live with an empty service-like environment and successfully opened the wizard. That correction is queued for the next rebuild; it is not in this image artifact. Other device testing can continue.

## Rebuilt local test image — 20261118T205402Z

Built from runtime commit `ecdc7553c630fb07d65a5656e42d53e6aeeb1430`.

Image: `source/rocknix/target/ButterflyOS-RGDS-Plus-bringup-20261118T205402Z-Specific.img.gz`

SHA-256: `b5f3f90d2ce32930b6b3766cdcd9ea69125233e629544c7942103816fa442379`

All artifact checks passed, including matching flash/update SYSTEM payloads,
SuperDrastic as the sole DS default, shared in-game saves with separate states,
first-boot device identity initialization, and single-seat touch handoff templates.
This supersedes the previous image's default-emulator and touch configuration.
Existing explicit emulator selections remain respected; normal DraStic is available.

Fresh-card testing remains required: first-boot wizard appears once; default DS
launch, in-game save/load, separate save states, sleep/resume, and menu touch after
quitting both DS launchers. The image has not been published or flashed.
Verification report: `../builds/20261118T205402Z/artifact-verification.json`.

## Queued after live testing of 20261118T205402Z

The user passed single-tap Back navigation, larger onboarding controls, and the
contextual help-strip layout on the local test device. Onboarding buttons use
larger touch targets and option text is about 20% larger, including its Wi-Fi
picker; normal Settings retains its original sizing. Successful Wi-Fi connection
messages in onboarding now auto-close after 1.5 seconds; errors remain manual.
Games and Favorites move Select → Menu Options to the lower help strip and center
Start on top. Settings hides Select and Start hints; Tools and Media retain their
existing layout. Both themes include the help-strip changes.

These source changes are queued for the next full image. Live frontend/theme
overrides reset on reboot and are not part of the already-flashed image.

## Startup improvements queued after live reboot tests

The RG DS Plus boot-order generator derives four unit overrides from the packaged
vendor units. Autostart, seat management, Sway, and volume alignment no longer put
the menu behind the complete multi-user/network-online startup path. Storage,
user configuration, InputPlumber, compositor configuration, and volume alignment
remain ordered before the frontend. Network services keep their readiness rules.
The generator excludes other device models and installer boots.

Frontend setup batches locale and quirk environment imports into one systemctl
call. The dual-screen launcher checks the Wayland socket and compositor IPC before
starting EmulationStation, avoiding the first-launch failure exposed by faster
setup. Timing instrumentation used live is excluded from production source.

The local test device passed touch, buttons, networking, and game audio after the
boot-order change. The final reboot had zero frontend restarts and no failed
services. Systemd's kernel-plus-userspace milestone improved from 23.593 s to
18.384 s; environment setup took approximately 0.29 s and compositor readiness was
logged at 20.92 s. These are startup milestones, not a measured first usable menu
frame. Repeat fresh-image and normal-boot qualification after the next rebuild.
Local evidence: `../benchmarks/boot-order-20261118/`.

The live boot-order unit overrides and temporary launcher service persist across
reboots on the test card. The next image carries the production generator and
launcher scripts directly; it does not require the temporary test service.

## Early boot branding queued

The initramfs rocknix-splash package now includes the existing ButterflyOS boot
art and the PPM renderer already used by the Flip build. The image is scaled with
its aspect ratio preserved. Rendering is gated by the exact RG DS Plus device
model; other models retain the upstream splash. The upstream source pin and
archive checksum are retained. No boot delay or animation loop was added.

Focused `rocknix-splash:init` compilation/installation passed, including the
packaged boot image. A host framebuffer fixture passed 16/32-bit rendering at
0/90/180/270 degrees. Device early-boot qualification remains pending the next
full image rebuild and flash. This changes the initramfs splash, not an internal
bootloader image. Animation is deferred until its display handoff is designed.

## Controller and lower-screen controls queued

RetroArch sessions now opt into shared Player 1 defaults for the built-in pad and
first external controller, with later pads using subsequent game ports. Controller
settings expose capture/test/reset for the external menu key. A device-scoped
helper provides Flip-style shortcuts on the built-in virtual controller and the
configured external pad without reading InputPlumber's physical input sources.
Gambatte's native R2 hold override is suppressed only in bridge-owned sessions,
allowing the frontend fast-forward toggle to remain enabled after release.

The non-DS RetroArch lower screen now offers nine large touch controls, display
FPS estimate, fast-forward status, state slot and available state thumbnail/time.
Load, replacing a state, and quit require confirmation. The launcher preserves
ROM paths containing spaces and selects the bottom-screen touch mapping; DS games
retain their existing game mapping.

Menu capture/opening and persistent fast-forward passed user testing; the user
approved the live panel for the next build. RetroArch, frontend and Gambatte builds
passed. Shortcut state-machine checks passed. Fresh-image, multiple-controller,
DS touch, and sleep/resume regression checks remain for the next image.
See CONTROLLER_PORT_PLAN.md and GAME_CONTROL_PANEL.md for scope and limitations.
