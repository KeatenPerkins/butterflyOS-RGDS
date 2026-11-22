# Flip parity checklist for RG DS Plus

Audit: 2026-11-19. This is a follow-up checklist, not authorization to implement
all entries. It supersedes older planning statements about disabled menu touch,
stock hotkeys, missing web transfer, and SuperDrastic being only proposed.
Source references: the Flip's documentation/FEATURES.md, emulator/menu patches
and device tools, compared with this repository's overlay and live-test notes.

## Already ported or implemented — qualify together in a fresh image

- Dual-screen ButterflyOS UI, console cards, Tools captions, White theme and pen
  navigation. Friendly Files and Web File Transfer tools are new RG DS work.
- Guided first-boot setup; manual Welcome & Setup restricted to Advanced Mode.
- Advanced Mode hides direct emulator launchers, preserving PortMaster/ScummVM.
- Flip-style RetroArch hotkeys, external M-button capture and shared Player 1.
- SuperDrastic gameplay/controller normalization and corresponding shortcuts.
- Full-screen Save State Manager and game-name/cover presentation.
- GB Special 3 palette default and palette-setting persistence correction.
- Flip developer scraper credentials, box-art defaults and thumbnail fallback.
- SSH branding/hostname, earlier menu startup and staged ButterflyOS boot splash.
- Both-screen idle blanking; initial lid sleep and charging tests passed.

These include live bind mounts and changes made after the last flashed image.
They are not all qualified in one newly rebuilt image. Closing the parity audit
requires a clean-card integration test rather than assuming live passes prove it.

## Remaining work, in recommended groups

### Release and data protection

- [ ] Device-specific updater with Stable and Testing channels. Port the Flip's
  download/staging locks, space/battery checks, checksum/archive validation,
  progress/finalization messages and restart-to-apply UX. Reject wrong-device
  payloads; never use the Flip or ROCKNIX update feed. Resolve private-repository
  asset distribution without embedding a personal token. Test retained settings,
  saves/artwork and an interrupted/corrupt download.
- [x] Automatic ordinary-save backup (implemented and installed live; user opt-in/full-image checks pending). Port opt-in settings, distinct source-card
  identities, version retention, 10% destination free-space floor and restore
  documentation. Adapt actual mount topology; do not confuse the merged library
  with two independent copies. Keep save states/database backups a separate scope.
- [ ] Persistent, bounded diagnostic logging. Review journal retention, flush
  policy, crash/game logs and an easy export tool without adding per-frame I/O.
- [ ] RG DS installation/recovery guide. Document stock-card restoration and
  device-specific recovery; this device boots our SD without the Flip's preloader
  procedure. Do not reuse Miyoo firmware or internal-boot modification tools.

### ButterflyOS-specific applications

- [ ] Blink: port save discovery, ZIP/header qualification, sprite extraction and
  refresh, inspection, transfers/events and safe writes; qualify controller,
  touch, dual-screen placement and supported saves.
- [ ] Bdex: import/export, duplicate filtering, collection database/recovery,
  inspector/stat graph/acquisition information and root-password web viewer.
- [ ] Bslap: dedicated backend/launcher, discovery and save backups, host/join,
  Gen 1/2/3 sessions and Time Capsule. Test against the Flip as well as locally;
  compare core/protocol versions rather than assuming both ARM64 devices match.
  DS hardware alone does not add Gen 4 Pokémon support to these tools.

### Everyday polish and hardware qualification

- [ ] Media playback and controls. Port the Flip's easier playlists/controls,
  test actual hardware decoding, aspect ratio, subtitles, seeking and exit; adapt
  a lower-screen touch panel for the RG DS rather than copying Flip display rules.
- [ ] SD Card Info and Format 2nd SD Card. Reuse interfaces/artwork and safe
  confirmation flow, but rediscover correct block devices and protected OS card.
- [ ] Quick Start, Controls Guide, System Manager and diagnostics/export tools.
  Use RG DS-specific controls, paths and help. Keep system/recovery actions
  appropriate to this device.
- [ ] Broader menu simplification. Compare the Flip's Settings order, advanced
  network/cloud entries, RetroAchievements account placement and missing-credential
  statistics guard. Current RG DS Advanced Mode only hides emulator tiles and
  the manual setup shortcut; it is not a complete port of Flip menu restrictions.
- [ ] Wi-Fi/Bluetooth radio behavior. Test independent toggles, real-state feedback,
  persistence, pairing and reconnect. Port fixes only where this hardware shares
  the same underlying problem.
- [ ] Battery/charging/brightness qualification. Measure live refresh, percentage
  behavior, charging indication, warnings and minimum brightness. Never transplant
  the Flip's 2/255 floor, battery kernel parameters or LED assignments blindly.
- [ ] Suspend/closed-lid wake protection. Test long sleep, both cards, charging,
  USB wake, Bluetooth, games and returned audio/touch. Consider the Flip's
  closed-lid re-suspend safeguard only after checking the RG DS wake sources.
- [ ] Controller/emulator regression. Remaining checks include a second external
  controller, independent Player 2, reconnect and per-game remaps. Other standalone
  emulators do not automatically inherit RetroArch/SuperDrastic shortcuts.
- [ ] PortMaster qualification. The launcher and artwork exist; test installation,
  a representative game, controls, saves and return to the menu on RG DS.
- [ ] Emulator performance/defaults. Benchmark this device before adopting Flip
  core defaults or clock policies. Check saved per-system/per-game settings,
  fast-forward, audio pacing and supported standalone alternatives.
- [ ] Finish visible branding and theme documentation. Audit update/about/support
  text and boot/shutdown transitions; adapt theme-creation guidance for two screens.

## Separate wishlist

Optional-tools download tab (installed apps stay in Tools), boot/shutdown
animation, and more advanced file-manager features are enhancements rather than
missing Flip parity. See PLATFORM_POLISH_PLAN.md and FILES.md.

## User priorities — 2026-11-19

The RG DS Plus has behaved as expected in testing so far. Flip hardware fixes
are references, not assumed requirements. Preserve working RG DS behavior;
investigate hardware changes only when measurements or a reproducible issue
justify them.

### High priority

- Automatic save backups.
- Blink.
- Bdex.
- Bslap.
- RG DS-specific updater, including Stable/Testing channels.
- Media Player.
- Settings cleanup.

### Low priority — address eventually

- Guides and branding.
- Controller and emulator qualification/tuning.
- Sleep-protection verification.
- Wi-Fi/Bluetooth testing.
- Advanced diagnostics.

Battery, brightness, charging and other device-specific work are not promoted to
high priority by their presence in the earlier Flip audit. Treat them as
issue-driven checks. SD Card Info/formatting and PortMaster qualification remain
unranked; do not silently put them ahead of the high-priority features.

### Suggested implementation sequence

Start with automatic save backups, then Blink, Bdex and Bslap. Complete updater,
Media Player and Settings cleanup as the other high-priority workstreams. This
sequence is a recommendation, not a user-mandated ordering within the high tier.
Qualify current accumulated changes together in a clean test image at a sensible
integration point. The updater and device identity checks must be ready before
any public release.

### Save-backup implementation update

Automatic save backups are installed live on the RG DS Plus. Both actual cards
passed isolated cross-card fixture tests; the setting remains off for user opt-in
testing. DS .dsv ordinary saves are included. See SAVE_BACKUPS.md.
