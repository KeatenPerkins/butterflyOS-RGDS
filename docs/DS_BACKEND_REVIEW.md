# DS backend review — 2026-11-16

## Current development device

The failed custom touch-hook experiment has been removed. The system's original
libdrastouch.so is exposed again (SHA-256
408ff83da5f21ad51a330b25ebc45f2d3685d5fd75ed0bcbf0c45f1943b291e0).
The dual-screen frontend is at the passing stage-one configuration: buttons work,
menu touch is disabled, and emulator input/display settings use the baseline.
Do not treat the later touch/fullscreen experiments as release-qualified.

## Reference source snapshots

- BananaLinux: c5dc6638ca20c79c7b0b22a12570d14f03011f6f.
- SuperDrastic public main: 930c4c5bb3e904557cd8cc42a01a4e27834f5ba1.
- SuperDrastic pinned by BananaLinux: 87e45514695da0839aaa8d77d73a0aa73f1a2428,
  version 0.5.0-beta.1-banana.2; research/SuperDrastic-Banana.
- BananaDS pinned by BananaLinux: 5ecd2f7be5014dfbd7e134b6feed11d956c3adfc;
  research/BananaDS/bananads.

These are references downloaded for review; they have not been installed on the
handheld. Public-main README still describes Plus support as in-progress, so
source availability is not evidence that our device integration is qualified.

## What Banana does differently

SuperDrastic is a companion library for Linux DraStic, not a new emulator core.
It replaces the presentation/input/audio path and sends each DS screen directly
to its panel through DRM/KMS. Its touchscreen reader uses raw evdev coordinates,
scaled into the displayed lower-screen rectangle. This bypasses Sway output
mapping, window placement and SDL touch normalization for DS gameplay.

BananaDS is a separate GPL-3.0-or-later melonDS-based emulator; Banana's selected
build uses melonDS's ARM64 JIT, ALSA and direct KMS output. Changing to BananaDS
would also require compatibility/performance and save-format testing. It should
not be described as a renamed version of DraStic.

## Exact relevant touch finding

SuperDrastic's src/dsflip.c, stylus_move(), explicitly documents DraStic's relative
stylus movement and cursor drift. It pins the cursor to a known corner before a
touch, then inserts EV_BARRIER: SDL_PollEvent returns zero once, ending the game's
poll loop. The target movement is delivered on the following frame because
DraStic sums each frame's deltas before clamping.

Our isolated resync test queued both moves in one frame, so it lacked this
essential boundary. That is a specific flaw in that experiment. The simultaneous
missing-panel regression was not separately isolated; do not claim that the
barrier explains that display failure.

## Recommended next test

Prepare SuperDrastic as a separate optional development launcher, retaining the
original launch path and all saves. Start from Banana's pinned revision. Check the
DraStic binary/build compatibility before enabling binary-specific optimizations.

The device currently has glibc 2.44, /dev/dri/card0 and Sway using seatd. These
satisfy important prerequisites in SuperDrastic's integration guide. Its VT
handover is therefore a promising route: let Sway release DRM ownership during
DS gameplay and take it back afterward. Keep ES windows alive (HideWindow off)
as the integration guide requires for this route. Do not stop sway.service from
inside the existing ES launch process: essway Requires sway, so that can also
terminate the launching process and game.

Initially disable optional CPU/GPU clock management, achievement integration,
resume behavior and shaders where possible. First qualify two-panel placement,
first-tap accuracy without edge calibration, drag/release behavior, controller
buttons, emulator menus, quit/return and repeat launches. Test sleep and audio
routes afterward. No full image rebuild is needed for the first optional test.

## Primary references

- https://github.com/JorreFog/SuperDrastic
- https://github.com/JorreFog/SuperDrastic/blob/87e45514695da0839aaa8d77d73a0aa73f1a2428/src/dsflip.c
- https://github.com/JorreFog/SuperDrastic/blob/87e45514695da0839aaa8d77d73a0aa73f1a2428/docs/INTEGRATION.md
- https://github.com/JorreFog/BananaLinux/blob/c5dc6638ca20c79c7b0b22a12570d14f03011f6f/docs/EMULATORS.md
- https://github.com/JorreFog/SuperDrastic/blob/5ecd2f7be5014dfbd7e134b6feed11d956c3adfc/bananads/README.md
