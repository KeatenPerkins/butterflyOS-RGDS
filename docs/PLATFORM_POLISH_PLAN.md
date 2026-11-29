# Platform polish and next-build plan

Current parity/status audit: [Flip parity checklist](FLIP_PARITY_CHECKLIST.md) (2026-11-19). Older planning sections below retain historical context.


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
| M + R2 | Save state |
| M + L2 | Rewind, when enabled |
| M + R1 | Toggle fast-forward |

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

## Stable and Development updates

RG DS Plus builds made with `tools/build_rgds.py` now stamp a device ID and
a UTC build timestamp in SYSTEM. On a build with those markers, open
**System Settings → Update Channel** and **Update ButterflyOS**. Stable is the
default. Development is opt-in and uses either the pinned local test feed below
or RG DS GitHub prereleases tagged `development-…`. Stable ignores prereleases
and development tags. A private GitHub repository requires authentication, so
the anonymous Stable feed is unavailable until a public release feed exists.

For a private test, build and flash a baseline with the updater, then build a
newer candidate. Prepare its OTA files from the complete build archive:

```sh
python3 tools/butterflyos-update-package.py   --build-tar source/rocknix/target/ButterflyOS-RGDS-Plus-bringup-<stamp>.tar   --tag development-<stamp> --output /path/to/feed/candidate
sha256sum /path/to/feed/candidate/butterflyos-update.json
```

Serve only the candidate feed directory from the workstation on the LAN, for
example with `python3 -m http.server --bind <workstation-LAN-IP> 8000 --directory /path/to/feed`.
Via trusted SSH, place the following in
`/storage/.config/butterflyos/update-development.json` on the test device:

```json
{
  "manifest": "http://<workstation-LAN-IP>:8000/candidate/butterflyos-update.json",
  "sha256": "<SHA-256 of the exact manifest bytes>"
}
```

Replace the example address with the workstation's private IPv4 address and
refresh the pinned hash for each candidate through SSH. The device checks the
pin before trusting the manifest and checks the archive's SHA-256 before staging.
Keep charger power connected and battery at or above 50%. After verification,
choose **Restart to Apply Update**. The boot installer shows phases for writing,
flushing, readback verification, boot-file updates, and finalization.

Run `python3 tests/rgds-ota-test.py` for the local package and staging smoke
tests. On the physical test card, verify that Development sees the candidate,
Stable ignores the LAN feed, and the reboot preserves saves, settings and
downloaded tools. Verify the new build timestamp and that the staged archive
is removed after success. RG DS uses the inherited in-place SD installer, so
keep a known-good image available for recovery during initial testing.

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
3. Qualify the RG DS Stable and Development updater on the test card.
4. Add media samples, test the existing backend, then change settings from data.
5. Build one integrated local image and qualify OTA through Development before Stable.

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

## Optional Tools downloads

Keep the existing Tools page as the installed-app grid. Baseline tools remain
available there immediately. Add a separate tab for optional downloadable tools;
once installed, those tools appear in the normal Tools section. Do not replace
Tools with an app store or require online access to use baseline tools.

The friendly Files app is the current priority. Its first live version replaces
the terminal interface behind Tools → File Manager on the RG DS Plus, with
browsing/touch controls below and details/progress above. See FILES.md.

### Independently versioned Pokémon apps

Blink, Bdex and Bslap will be installed/updated through the optional Tools download
tab on both devices, with hardware-specific builds and explicit shared protocol/
backend compatibility. Keep local binary integrity checks separate from peer
compatibility. Structure the RG DS port as dedicated packages now; the catalog UI
can follow. See POKEMON_APP_PACKAGING.md.

## Performance follow-up after OTA baseline reflash

The November 22 sample used the November 21 RG DS Plus image. The flash image
was about 1.3 GiB compressed, with 4,318 MiB in the unpacked /usr tree. The
largest size candidates were RetroArch cores (1,211 MiB, including 358 MiB for
current MAME and 172 MiB for MAME 2010/2015), Wine libraries (525 MiB), ScummVM
standalone and Libretro (238 and 131 MiB), Libretro databases and shaders
(about 400 MiB combined), and themes (131 MiB before deduplication).

The live menu had about 490 MiB available RAM and about 80% aggregate CPU idle
in two short samples. Shares of one core were 21–22% for EmulationStation,
7–8% for InputPlumber, 7% for Sway, and about 6% for PipeWire and its PulseAudio
server combined. EmulationStation and Sway resident memory was about 180 and
50 MiB respectively. This was a menu sample with no emulator running.

After the reflash, time both the first boot and a normal reboot to the first
usable menu. On the sampled boot, userconfig took 20.5 s and autostart 9.7 s
on the critical path. Separate first-boot configuration copying, library cache
setup and locale setup, and trace inherited hooks for missing Weston files and
32-bit graphics libraries. For menu CPU, compare static screens with audio and
video previews controlled. Verify both displays, touch, transitions, and audio
before keeping redraw or service changes.

For image size, audit Wine and Box64 against PortMaster dependencies, keep
standalone ScummVM while assessing the duplicate core, then audit arcade
ROM-set compatibility, databases and shaders. Measure the compressed image and
OTA package for each candidate. Keep this work separate from the initial OTA
qualification build.

### Normal cold-boot baseline and autostart profiling

The November 23 baseline was three manual counts from the green power light
to the first usable menu on the configured RG DS Plus. The runs were 25, 24,
and 22 seconds, for a 24-second median. A normal boot's systemd log showed
10.361 seconds in `rocknix-autostart.service` and about 87 ms in
`userconfig.service`. Keep the same test card and network setup for comparisons.

The development build in `patches/0034-rgds-time-autostart-hooks.patch`
records elapsed milliseconds and exit status per hook in
`/var/log/butterflyos-autostart-timing.log` on RG DS Plus. The timer reads
monotonic uptime. The hook order stays the same. Save the timing log after a
normal cold boot and use `systemd-analyze critical-chain sway.service` to
account for time outside the measured hooks. The reboot that installs the OTA
includes update work, so exclude it from the cold-boot comparison.

The normal boot profile on build `20261123T140853Z` confirmed 4.30 seconds
for `054-tool-apps` and 9.80 seconds for all autostart hooks. The post-update
hook was 30 ms on that boot.

The Tools optimization changes RG DS startup order so stock module sync and
OTA migration finish before downloaded shortcuts are reconciled. Stock sync
preserves generated launchers and icons and refreshes the stock gamelist when
its source changes. Matching installed tool shortcuts skip full payload reads
and disk writes during startup. Repairs and app launches still verify package
files. A disposable menu on the RG DS took 0.965 seconds to repair for four
installed tools and 0.029 seconds to check unchanged. The cold-boot comparison
still needs an installed OTA test with the profiler enabled.
