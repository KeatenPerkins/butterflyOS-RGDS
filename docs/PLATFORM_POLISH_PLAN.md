# Platform polish and next-build plan

Audit: 2026-11-16. This applies to the RG DS Plus repository only.

## Decisions and current status

- Keep existing ROCKNIX M-button shortcuts while the user tests what feels natural.
- Keep the passing dual-screen frontend with menu touch disabled for now.
- Evaluate SuperDrastic separately; see DS_BACKEND_REVIEW.md.
- No release, repository visibility change, updater installation, or full rebuild
  has been performed as part of this audit.

## Current controller shortcut defaults

The built-in controls are exposed by InputPlumber as a virtual DualSense. The
following are the source autoconfiguration defaults, not a completed physical
qualification. M is the controller's Guide/Menu button (button 10).

| Input | RetroArch action |
|---|---|
| M + Start | Exit emulator |
| M + X | Toggle RetroArch menu |
| M + Y | Toggle FPS |
| M + A | Pause/resume |
| M + B | Screenshot |
| M + L1 | Load state |
| M + R1 | Save state |
| M + L2 | Rewind, when enabled |
| M + R2 | Hold fast-forward |

Check built-in controls first, then Bluetooth, reconnect/fallback, and player 2.
Standalone emulators and mpv have their own mappings. Do not apply the Flip's
custom command handler or change these defaults until the user selects a layout.

Source: projects/ROCKNIX/packages/emulators/libretro/retroarch/retroarch-joypads/
gamepads/Sony Interactive Entertainment DualSense Wireless Controller.cfg.

## Branding

Staged for the next build:

- Reuse the existing ButterflyOS text SSH banner from the Flip project.
- Default hostname butterflyos-rgds, replacing the RK3566 build-family hostname.

Neither change has been deployed live or verified in a rebuilt image. Existing
user-selected hostnames should be preserved when the later migration is added.
Remaining audit: SSH welcome/issue text, frontend version/about labels, update
screens, support links, splash, and password-setting UI. Keep upstream license
and copyright attributions. The inherited OS_NAME/installer archive naming is
still ROCKNIX internally; qualify updater/boot compatibility before changing it.

## Stable and Testing updates

The current updater still POSTs to https://update.rocknix.org. It has not yet been
converted for this device. Do not use that path to distribute ButterflyOS builds.

Proposed menu: System Settings > Update ButterflyOS > Update channel:

- Stable (default): only published, non-prerelease RG DS Plus builds.
- Testing (opt in): newer candidate prereleases, plus stable builds so a tester
  can continue after a candidate is promoted.

Use the RGDS repository only: KeatenPerkins/butterflyOS-RGDS. Never use the Flip's
release feed even though both builds are aarch64 and share an RK3566 build family.
Check the installed device marker and the actual DT model, the manifest's device
and architecture, archive identity, size and SHA-256 before staging anything.
Reuse the Flip updater's validated staging/locking/archive checks where applicable,
but audit the RGDS boot installer and package layout separately.

Each image needs a unique monotonically ordered build identifier, including
multiple candidates built the same day. Display release version and build ID.
An eight-digit date alone is insufficient for candidate retesting. Explicit
reinstall/downgrade should be separate from normal update checks.

Workflow:

1. Build the candidate once and generate matching metadata/checksums.
2. Publish it as a prerelease for opt-in Testing, without changing Stable.
3. Test downloading, checksum verification, reboot installation, settings/saves,
   both displays and recovery on the local test device.
4. Promote that same tested artifact to Stable; do not rebuild during promotion.
5. Verify a Stable device sees the promoted build and Testing remains opt in.

GitHub CLI confirmed the repository is PRIVATE on 2026-11-16; the GitHub app
connector cannot access it. Anonymous devices cannot fetch private release assets.
Use a controlled LAN staging feed during private development, or decide on a
public release-asset endpoint before enabling internet updates. Do not embed a
personal GitHub token in the image. A public prerelease is opt-in, not secret.
No repository visibility or publication changes are authorized by this plan.

Tests for implementation: channel isolation, wrong-device rejection, corrupt or
interrupted download, out-of-space staging, same-day build ordering, promotion
without re-download where practical, update progress, and post-reboot identity.
A download reaching 100% must move to explicit verification/install preparation
status instead of leaving a silent 100% screen.

## Media playback

Installed device audit: mpv 0.41.0, FFmpeg libraries 9.0 and libplacebo 7.370.0.
Configuration requests v4l2request, then v4l2request-copy, then automatic fallback;
RK3566 builds also set hwdec-codecs=all. mpv lists those compiled backends and the
device exposes /dev/video0..2 and /dev/media0..1. This is not proof of actual
hardware decoding for a particular file. The ffmpeg command-line program was not
found on the handheld; generate controlled samples on the PC instead.

Current mpv config requests Vulkan. Qualify the graphics API on this actual Mali
stack rather than assuming it is the best choice. Start playback on the top panel
with the lower panel available for a future controller/status UI; do not spread a
single video across the physical seam. Test native resolution and preserve aspect.

| Sample | Purpose |
|---|---|
| H.264/AAC MP4, 480p and 720p at 30 fps | Baseline playback, audio and hardware decoding |
| H.264/AAC MP4, 1080p30 then 1080p60 | Scaling and throughput |
| HEVC 8-bit MKV, 720p/1080p | Decoder compatibility |
| HEVC 10-bit MKV, 1080p | Separate codec/profile qualification |
| VP9/WebM | Alternate decoder path |
| MP3, AAC/M4A, FLAC and Ogg | Audio-only playback and folder playlists |
| A long file, chapters and subtitles | Seeking, resume, text scaling and A/V sync |

Record the selected decoder and GPU backend, dropped frames, CPU load, A/V sync,
rendering defects and temperature. A clean codec-support listing is insufficient.
First prove each sample plays; then do a longer representative run.

Also qualify A/B/menu exit, seeking, volume, pause, next/previous tracks, touchscreen
behavior, headphones, lid sleep/resume, unplugging power and return to the UI.
The inherited input.conf only explicitly maps L1/R1 to volume changes; inspect
mpv's remaining built-in defaults before presenting a complete control guide.
The Flip's richer playlist/controls wrapper is a useful source reference, but
should be ported independently from its device-specific controller logic.

## Suggested work order

1. Qualify the SSH banner/hostname and finish visible branding.
2. Test and document existing M shortcuts without changing them.
3. Implement Stable/Testing selection, RGDS identity and update validation.
4. Add media samples, test the existing backend, then change settings from data.
5. Build one integrated local image and qualify OTA through Testing before Stable.

## Bundled PICO-8 launcher

Prepared device quirk 051-butterflyos-pico8 for the next build. Device quirks run
before common startup, so it creates .disable_splore before the upstream
010-pico8 script can generate Splore.png. It removes only an existing empty,
non-symlink placeholder. User cartridges and nonempty files are preserved.
Verified removal, prevention of regeneration, and preservation using a temporary
folder and the actual upstream startup script. Live test card remains unchanged.

### Built-in controller status filter (next rebuild)

Patch 102 excludes the RG DS InputPlumber virtual DualSense from the controller
status indicator, scoped to ButterflyDualScreen mode. It matches both the exact
controller name and its virtual UHID sysfs parent, leaving physical USB and
Bluetooth controllers visible. This affects the status icon only, not player
assignments or input handling. The live binary has not been replaced for this
change. Confirm external-controller connect/disconnect indicators in the next
image test; an external controller deliberately virtualized as another DualSense
would need source-aware identification rather than this physical-path filter.

### Primary status bar above lower-screen menus

Patch 103 keeps clock, controller activity and battery/network indicators on the
primary display in ButterflyDualScreen mode, including full-screen Settings on
the lower display. Single-screen full-screen-menu rules remain unchanged.
Focused frontend build passed and was installed live. Captures confirmed Settings
on DSI-1 and clock/Wi-Fi/charging battery on DSI-2 with the carousel still visible.
Patch 102 is now also live: the built-in controller icon is absent as intended.
External-controller connect/disconnect indication still needs a physical test.

## Nice to have: lower-screen controls for single-screen games

Inspired by the BananaOS layout observed on the comparison device: keep gameplay
on the top screen and show large touch controls on the lower screen for Save
State, Load State, Emulator Menu, Fast-forward and Quit. Show matching physical
hotkeys, the selected state slot and whether fast-forward is active. Protect Quit
against accidental taps.

Start with RetroArch's supported command interface; standalone emulators need
separate integration and should show only supported actions. This depends on
resolving touchscreen ownership between the frontend and running emulators.
Optional future feature, not part of the current test image or a release blocker.

### BananaOS game-panel implementation reference

Reviewed local BananaLinux revision c5dc6638ca20c79c7b0b22a12570d14f03011f6f:
`ui/src/main.cpp` (gamePanel and launch), `ui/src/settings_gamepanel.cpp`
(rendering/touch), and `system/rootfs/usr/libexec/banana/run-retroarch`.
The menu retains the non-game display and its touchscreen; a DRM lease grants
only the game display to RetroArch. A FIFO at `/run/banana/retroarch.cmd` carries
SAVE_STATE, LOAD_STATE, MENU_TOGGLE, FAST_FORWARD and QUIT to RetroArch stdin
with `stdin_cmd_enable=true`. BananaFront answers the same command vocabulary.
Touch activates on release only when press/release hit the same tile. This is
command delivery, not synthetic controller-button chords.
Our Sway-based stack should reuse the command-channel concept, but needs its own
lower-screen UI/input ownership and launcher lifecycle. Do not transplant the
DRM lease path into Sway without a separate design/test. Keep physical gamepad
input assigned to the emulator and touch assigned to the control panel.
