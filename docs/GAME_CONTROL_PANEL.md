# Lower-screen game controls — local prototype

For non-DS RetroArch games on either RG DS model, the lower screen shows large touch
controls for the menu, fast-forward toggle, FPS overlay, save/load state, rewind
step, state-slot selection and quitting. The screen also shows the current slot,
its available state thumbnail and save time, and current fast-forward status.
Display FPS is an estimate from RetroArch's presented-frame counter over the
polling interval; it is not a measurement of game-speed percentage or frame pacing.

Load, quit and replacing an existing state require a second tap within four
seconds. A new state can be saved with one tap; the saved indication waits for
the state file to change. Ordinary in-game saves are not edited by the panel.
The state preview preserves its image's aspect ratio. Rewind step depends on
rewind being enabled and supported in RetroArch.

The panel uses the installed lowerdeck SDL2 binding with a ButterflyOS layout.
It polls localhost RetroArch status twice per second, runs queries off the touch
thread, redraws on state changes, and exits when that RetroArch process ends.
It returns keyboard focus to the game after a released touch. The gamepad helper
continues to handle physical controller shortcuts independently.

DS and 3DS games keep the existing game touchscreen mapping. Non-DS RetroArch
uses the bottom-screen menu mapping so pen coordinates match the control panel.
The device-specific vertical-check integration selects this panel instead of the
existing lowerdeck interface. It reads RetroArch's null-separated command line
to preserve ROM filenames containing spaces. Other devices retain their setup.
Standalone emulators are not covered by this first prototype.

Live source and bindings are staged on the local test device. The preview was
visually inspected with Pokemon Blue: game continued, status queries responded,
and an existing state thumbnail appeared. The user approved the live panel for the next rebuild. Fresh-image qualification
should still cover state operations, normal game exit, controller hotkeys,
relaunch, DS touch regression and lid sleep/resume.

The live systemd unit is butterflyos-game-panel-live.service; the automatic next
launch uses vertical-check. Local test files are under
/storage/.config/butterflyos-tests/game-panel and
/storage/.config/butterflyos/game-panel. These changes have not been released.

## Touch keyboard

The panel opens the keyboard automatically for C64, Amstrad CPC, ZX Spectrum,
DOS, and other recognized computer systems when they run in RetroArch. In any
game with the panel, tap **Keyboard** to open it and **Game controls** to return.
Shift, Ctrl, and Alt latch for the next key. Shift also shows the shifted
punctuation on the keycaps. The keyboard temporarily directs keys to the game
through RetroArch's Game Focus mode and restores the previous focus mode when
you return to the controls.

For the next image check, type at the C64 BASIC prompt, enter a command in
Spectrum or CPC, then check a DOS game for punctuation, arrows, and a modifier
chord. Return to Game controls and verify the normal shortcuts and game exit.
Use an ordinary console game to check that its panel still starts with Game
controls.


### Computer-specific keyboard keys

The touch keyboard uses the active RetroArch core to label special keys.

| Core | Keys |
| --- | --- |
| VICE C64, C128, and VIC-20 | RUN/STOP, RESTORE, CLR/HOME, DEL |
| VICE Plus/4 and C16 | RUN/STOP, CLR/HOME, DEL |
| Caprice32 | COPY |
| Fuse | CAPS SHIFT and SYM SHIFT |
| Atari800 | OPTION, SELECT, START, HELP |
| PUAE | HELP, Left Amiga, Right Amiga |
| Hatari | UNDO |
| blueMSX | GRAPH, STOP, SELECT |

DOS and cores without a dedicated layout use the standard keyboard. For
the Spectrum, tap CAPS SHIFT or SYM SHIFT, then tap the key to combine with it.
