# RG DS Plus controller integration

Current parity/status audit: [Flip parity checklist](FLIP_PARITY_CHECKLIST.md) (2026-11-19). Older planning sections below retain historical context.


Requested: retain built-in controls, assign external controllers consistently,
and expose a configurable external-controller menu button using the Flip UX.

The Flip implementation is a reference, not a direct device configuration copy.
It uses RetroArch patches 0013 (local command socket), 0014 (built-in fallback),
0015 (shared Player 1 defaults), launcher/settings integration, the
butterflyos-menu-hotkey helper, and ES patch 011 for capture/test/reset controls.

The RG DS Plus combines gpio-keys-control and adc-joystick through InputPlumber.
Its built-in gamepad is a virtual DualSense with a separate virtual keyboard.
The virtual motion-sensor node must not count as another player. Identify the
built-in pad from its virtual sysfs ancestry, not merely its DualSense name, so a
real DualSense remains eligible as an external controller. Never open the
InputPlumber-owned physical gamepad event devices for capture or forwarding.

The user selected shared Player 1: built-in and the first external controller
share the first game port; subsequent external controllers use Players 2, 3, 4.
Hotplug/reconnect and explicit game-remap qualification remain required.

Start with ordinary RetroArch games. DraStic and SuperDrastic use their own input
paths and require separate qualification; do not imply RetroArch changes cover
all emulators. The newer RG DS Plus RetroArch source needs patch-context review.

Hardware qualification needs one external Bluetooth controller, then a second:
menu navigation, player assignment, single-shot menu button, hotkey chords,
disconnect/reconnect, built-in fallback, independent Player 2, game exit, and reboot.
At initial inspection only InputPlumber's built-in virtual controller was present.

## Live implementation, pending qualification

The newer RetroArch receives an opt-in default port map (physical slots 0/1
share game port 0, later slots shift down one). First-press assignment retains
its own behavior, and ordinary explicit core/game remaps still load after defaults.
The standard udev session uses identity joypad indexes, keeping the virtual
built-in controller first; SDL sessions retain existing assignment. The launcher
binds its RetroArch command socket to localhost for the external menu helper.

The helper identifies USB/Bluetooth gamepads through sysfs bus and key capabilities,
excludes virtual USB inputs and non-gamepad sensor devices, and never reads the
InputPlumber-owned physical buttons or sticks. Capture/test/reset menus reuse the
Flip interaction: capture the same button three times within eight seconds. The
daemon forwards the saved key release to the local RetroArch MENU_TOGGLE command
while RetroArch is running. Native built-in hotkeys are retained.

Both frontend and RetroArch compiled. Metadata checks detect only the paired
8BitDo SN30 Pro+. The live frontend, scripts, and RetroArch are bind overrides and
reset on reboot; the helper is under /storage/bin with a runtime systemd unit.
Live backups are in /storage/.config/butterflyos-tests/controller-port/. A Pokémon
Blue ROM was copied for testing; no save was copied or replaced. Manual tests pending.

## Fast-forward ownership correction

The full hotkey handler now covers the built-in virtual DualSense target and the
configured external controller. Raw InputPlumber physical sources remain excluded.
The configured external menu key and built-in Guide key use Flip-style chords;
keyboard hotkeys remain native. Native RetroArch gamepad hotkeys are disabled only
when automatic hotkeys and this bridge are enabled, preventing duplicate actions.
Persistent reader state survives long button holds; trigger thresholds come from
the controller's advertised axis range.

Live testing found Gambatte's own R2 hold-to-fast-forward override cancelling the
frontend toggle on release. The Gambatte patch suppresses that built-in override
only when BUTTERFLYOS_HOTKEY_BRIDGE=1. Other sessions retain upstream behavior.
Focused RetroArch/Gambatte package compilation passed; the corrected core is
prepared for live retesting. Configurable menu capture and in-game menu opening
have passed, but full shortcut, shared-player and reconnect qualification remain
in progress.

The user passed menu capture, in-game menu opening and the corrected persistent
fast-forward toggle. These changes are committed for the next test image alongside
the lower-screen panel. Multi-controller assignment/reconnect and standalone DS
controller handling remain separate qualification items.
