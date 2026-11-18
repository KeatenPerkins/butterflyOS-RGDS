# RG DS Plus interface port

## Live first pass — November 16, 2026

The ButterflyOS and ButterflyOS White themes are staged independently of the
Flip project. Standard ButterflyOS is selected on the development device; the
previous settings are backed up at
`/storage/.cache/butterflyos-theme-before-20261116/es_settings.cfg`.

The menu renders at 1024×768 on DSI-2. Its screenshot is saved outside Git at
`../captures/rgds-butterfly-theme-20261116.png`. The theme loads and the frontend
service stays active. The imported `helpsystem.size` property is unsupported by
this frontend; it has been removed from both theme sources for subsequent loads.

This pass changes artwork, colors and theme layout. The upstream system carousel
is still present: this is not yet the Flip's Games/Favorites/Media/Tools/Settings
home hierarchy. The second panel retains upstream behavior. Both facts need to be
considered when evaluating this first preview.

The source package and theme dependency are included in the next image build,
with assets copied from the RG DS repository's overlay. The build runner records
overlay checksums. No full image rebuild has been started for this preview.

## Bring-up results

The user reports successful Mario Kart DS and Picross launch in DraStic, touch
input, audio, short lid sleep/resume including gameplay, and charging while asleep.
The initial source/display inspection detected both 1024×768 panels, native
controls, hall sensor, audio devices, expanded storage and no failed services.
This is an initial functional pass, not extended reliability qualification.

## Next work

1. Review theme readability, card sizes, game-list layout and controller hints
   at the actual panel resolution; retain both color variants.
2. Port the home hierarchy and settings deliberately against this newer
   EmulationStation. Do not copy the Flip's power, preloader or hardware quirks.
3. Define the second panel's menu role. A useful direction is artwork/details
   and control hints while the primary panel handles navigation, followed by
   explicit touch interactions once the rendering layout is established.
4. Port Blink, Bdex and Bslap packaging, display scaling and controller handling;
   validate save paths and emulator/link compatibility on this device.
5. Retest game launch/return, audio and lid sleep after frontend changes.

## Live two-screen prototype

The locally compiled frontend now keeps Games, Favorites, Media, Tools and
Settings on the primary panel and renders the selected section on the lower
panel using another SDL window with the existing OpenGL context. Navigation
reuses the existing ES game-list/controller behavior. The user confirmed the
initial Games preview and A/B browse/return flow. A subsequent build adds empty
Settings/Media retention, section ordering, lower-panel dialogs, touch focus and
deferred presentation of both windows. Those refinements still require hands-on
qualification. The lower console-art panel remains unfinished.

The live binary and launcher are in `/storage/.config/butterflyos-ui/`. A service
override under `/run/systemd/system/essway.service.d/` selects them; the system
binary is untouched. Reboot removes that runtime override. Home/theme settings
persist separately; this is not yet a self-contained flashed UI build.

The pre-prototype settings, system list and compositor configuration are in
`/storage/.cache/butterflyos-dual-ui-before-20261116/`. The stock system-list
configuration was a symlink into the read-only image; the live test uses a local
copy and records the original link target. Run `tools/rollback_live_ui.py` on the
handheld to restore the backed-up configuration and original frontend launcher.

Build logs are `../builds/dual-screen-ui-build.log` and
`../builds/dual-screen-ui-refinement-build.log`. Both focused frontend builds
completed successfully. The first prototype logged one SIGSEGV and restarted;
it is not qualified as stable. The refined version initially reported zero
restarts, but has not yet passed extended testing.

Sway now hides the pointer after 1 ms on the Plus menu configuration instead of
the inherited 1000 ms. This should reduce transition cursor flashes; verify by
launching and exiting DraStic.

## Settings navigation correction

The user found that Settings was only a small preview and required A to open
a second dialog. Patch 092 removes the cached preview and opens one Window-owned
menu when Settings is highlighted. Up/Down and A operate that menu directly;
Left/Right switch home cards, and B/Start at the root return to Games. Menu
recreation preserves this embedded behavior. FullScreenMenu is enabled for the
device. Patch 093 stops the home carousel when focus enters Settings to avoid
carrying a held navigation input into the new menu.

The focused build completed successfully (`../builds/dual-screen-settings-build.log`)
and the binary/configuration were applied live. Startup health passed; direct
navigation, nested-menu return and sizing still require user confirmation.

## Revert the live theme

Select the original theme in UI settings. For exact settings restoration, stop
`essway.service`, restore the backed-up `es_settings.cfg`, then start the service.
The original theme and hardware services have not been removed.

### Settings carousel completion

The embedded Settings menu takes ownership of frontend updates. Opening it while
its home card was still animating left that card off-center and undersized.
Patch 095 finishes the selected card's animation before pushing the menu.
Keyboard navigation had passed the previous probe, but physical navigation at
Settings remains pending user verification. The first physical input recorder
failed because InputPlumber hides the physical event node; it captured no data.
The new user-supplied RGDS icon replaces the Flip artwork in both theme variants.

### Smooth Settings transition

Physical navigation improved after patch 095, but the forced completion made
Settings snap into place. Patch 096 instead lets the normal SystemView and
carousel animations finish before opening the embedded lower-screen menu.
This preserves the existing animation and avoids freezing it under the modal.

Patch 096 built successfully and was deployed live. The keyboard navigation probe
completed Settings entry, submenu entry/back, and return to Games. Frontend
reported running with zero restarts. Physical transition smoothness awaits user
confirmation.

### Lower-screen grid header and hints

Grid previews use the selected entry's bound name as the header instead of the
section name. Patch 097 updates grid details while a dual-screen preview is
visible without focus. The selected title below the grid is removed; Search stays
at the lower left and Options moves to the lower right. Both theme variants use
three columns and two visible rows with a brighter, outer-right scrollbar.
The upstream scrollbar appears on movement and fades after inactivity.

Live verification: built/deployed patch 097; settled capture confirms Nintendo DS
as the selected-item header, visible grid tiles, Search left and Options right.
The current Games group has only two items, so scrollbar overflow has not been
qualified on that screen. No service restart was reported after deployment.

The Start hint is shifted right by 4% of screen height in both theme variants,
reducing the icon-to-label gap to match the Select/Shutdown hint more closely.

### Dual-screen controls

Patch 098 reserves L1/R1 for previous/next home section. D-pad and accept/search/
options input goes directly to the lower browser when a home section is selected.
Left/right no longer redirects to the upper carousel. Embedded Settings uses
shoulders for home navigation and keeps D-pad input within its menu.

Patch 098 built and deployed live. The keyboard probe moved the lower selection
with Left/Right while Games stayed selected above, scrolled to PlayStation with
the right-side scrollbar visible, switched to Settings with L1, moved down a
Settings row, and returned to Games with R1. Service reported running with zero
restarts. Physical buttons and touch remain for user confirmation.

### Touch routing confirmed live

User confirmed taps and drag scrolling after mapping Goodix directly to DSI-1,
using identity calibration, and also attaching it to seat0. The old half-desktop
calibration combined with direct output mapping was inappropriate for the menu.
Saved live Sway configuration with a backup at config.before-butterfly-touch.
Patch 0006 now applies these device-gated rules in the RG DS touchscreen block
(the earlier prototype mistakenly placed its conditional in the AYN Thor block).
DraStic retains a rule restoring its original half-desktop calibration. Regression
check still needed: DS touch during gameplay and menu touch after leaving a game.

### DraStic placement after frontend changes

Live capture showed a decorated 2052x770 DraStic window offset to (382,203),
cropping the game across both panels. Applied borderless floating placement,
2048x768 at (0,0); subsequent captures show each DS screen filling its panel.
Saved the rule live and in patch 0006. No game restart was needed. The menu's
explicit map_to_output DSI-1 is also saved globally, because a for_window-only
mapping was not sufficient across configuration reloads. DS touch and exit/
relaunch/menu touch are pending user regression checks.

Follow-up regression: user reports a DS keyboard tap selecting the adjacent key
on the right after window alignment. Touch is delivered, but accuracy is not yet
qualified. Read-only hook snapshot: physical 2048x768, lower touch rectangle
(1024,0,1024,768), horizontal extra scaling enabled. Do not mark the combined
menu/game touch change stable until the offset and handoff tests pass.

User reports substantially improved DS touch accuracy after tapping the far-right
edge and then the intended key. This suggests relative stylus cursor drift; the
edge tap is a diagnostic workaround, not a qualified persistent fix. Do not add a
calibration offset based on this test. A rendered-stylus snapshot attempt produced
no usable result and was ended; debugger detached and the game resumed normally.

### Controlled DraStic baseline comparison

After broader user-reported DraStic problems, preserved current UI settings,
Sway configuration, runtime unit override, and drastic.cfg under
/storage/.cache/butterflyos-ui-before-drastic-isolation-20261116. User exited the
game before reset. Prepared guarded baseline restoration of the original frontend
and pre-dual-UI configs plus a Sway restart to clear inherited seat assignments.
The installed libdrastouch.so SHA-256 matches the original built image exactly:
408ff83da5f21ad51a330b25ebc45f2d3685d5fd75ed0bcbf0c45f1943b291e0.
UI work remains in the repo and custom binary for later reintroduction.

Baseline retest opened the game correctly but user reported no buttons or touch.
InputPlumber logs contain Tokio worker panics from the earlier synthetic
CompositeDevice.SendEvent diagnostics. The daemon had remained alive afterward,
so a running unit alone was insufficient validation. Preserved its full journal
and controller capture, then stopped the title-screen test/frontend and restarted
InputPlumber, Sway and the original frontend for a clean retest. Avoid composite
SendEvent injection; the keyboard target API used by navigation probes is separate.

### Baseline confirmed by user

After the clean input/compositor/frontend restart, user confirmed that everything
works perfectly, including DS buttons and touch. Saved the tested configs, input
journal and binary hashes on-device at
/storage/.cache/butterflyos-drastic-known-good-20261116 and copied the archive to
bosRGDS/device-backups/rgds-drastic-known-good-20261116.tar.gz. This establishes a
working reference; it does not distinguish all effects of the configuration
rollback from those of restarting the previously panicked input daemon. Keep the
new dual-screen frontend disabled until reintroducing changes in controlled steps.

### Stage-one reintroduction

Restored the preserved custom frontend, groups and UI settings after confirming
no game was open. Used the known-good baseline Sway configuration with only the
bottom frontend window placement/power rules and cursor-hide duration changed.
Baseline touchscreen calibration and seat rules remain unchanged. Disabled touch
inside EmulationStation only for this stage, avoiding mismapped menu taps while
checking buttons and DS gameplay. InputPlumber was not restarted or injected into.
Helper: tools/reintroduce_live_ui.py. User DS regression result pending.

User confirmed stage one is still good: the custom dual-screen frontend with
baseline touch routing and menu touch disabled retains working DraStic. Saved
this checkpoint at /storage/.cache/butterflyos-stage-one-good-20261116.

### Stage-two touch test

Enabled EmulationStation touch using the passing stage-one Sway configuration
plus two per-window rules: Bottom uses identity calibration mapped to DSI-1;
DraStic restores baseline half-desktop calibration mapped to DSI-2. No seat
assignments or emulator window dimensions were changed, and InputPlumber was not
restarted. Helper: tools/enable_live_menu_touch.py. Touch accuracy, drag scrolling
and a touch-launched DS game remain pending physical user verification.

Sway logs showed the Bottom rule applying, then the frontend's existing reload
rule resetting runtime input settings to the udev calibration. Stage-two helper
therefore also sets identity/DSI-1 as config defaults; DraStic keeps its per-window
baseline calibration/output override. No new seat attachment is added.

Stage-two clarification: user had verified menu touch only, not the DS portion.
A subsequent pen-launched DraStic window reproduced (382,203,2052,770) placement.
Applied only `fullscreen enable global` to the running DraStic window; captures
show both full panels aligned. Testing native compositor fullscreen as an
alternative to forced floating sizes; game touch, buttons and emulator-menu
behavior remain pending. No persistent global-fullscreen rule applied yet.

### Isolated relative-stylus alignment experiment

Desktop-wide fullscreen fixes pen-launched display origin, but user again needed
a top-right tap for accurate game touch. Prepared an opt-in DSHOOK_RESYNC_TOUCH
hook experiment outside the next-build source at bosRGDS/builds/drastic-touch-test.
For each touch down it returns a non-pressing relative motion to the top-right
corner, then the requested coordinate motion and press in order. This tests cursor
synchronization without a physical calibration tap. Compiled successfully; mounted
temporarily over /usr/lib/libdrastouch.so after confirming the game was closed.
The original squashfs file is unchanged. Test library SHA-256:
2538fae416a7100138afb0ce2644ace03ccb659287f12f2608bebda8be5765a1.
Enabled only via /storage/.config/profile.d/051-drastic-touch-test. Sway has a
candidate global-fullscreen rule for DraStic. Physical accuracy, release/drag
behavior and emulator-menu regression checks pending. Do not ship yet.

The resync-hook experiment regressed lower-panel rendering and was rolled back,
along with its fullscreen rule/profile. Restored stage-one custom frontend with
menu touch disabled and original emulator library; verified its original hash.
Reviewed BananaLinux, SuperDrastic and BananaDS instead. See DS_BACKEND_REVIEW.md
for the exact frame-boundary requirement in SuperDrastic's proven stylus code,
backend distinctions and a proposed isolated direct-KMS launcher test.

### Dual-screen idle blanking

Patch 099 renders the existing black/dim screensaver layer on the secondary
window as well as the primary, gated by ButterflyDualScreen and allowSleep().
Video/slideshow screensaver rendering is not duplicated. This mirrors existing
frontend blanking; it does not power off DRM outputs or change kernel suspend.
Built successfully and deployed with a binary-only swap, preserving the passing
stage-one Sway/touch settings and menu-touch-disabled preference.

Live check used a temporary 3000 ms black screensaver, then a virtual keyboard
wake. Both idle PNGs are entirely black (all RGB channels zero), and both wake
captures contain UI again. Original screensaver settings restored in finally;
frontend active with zero restarts. Artifacts: bosRGDS/captures/rgds-idle-test.
Helper: tools/test_live_idle.py. User can confirm the normal idle timeout next.

### Save State Manager port

Patch 100 ports the Flip's full-screen Save State Manager (patches 055/056) onto
the current RGDS frontend. It retains game name/artwork, readable launch choices,
three newest real states and More Save States, plus existing copy/delete actions.
The existing dual-screen modal routing places it on the lower screen. It remains
limited to games supported by SaveStateRepository (RetroArch), and does not change
DraStic, state formats, hotkeys or automatic-save policy. Live qualification pending.

### Save State Manager port

Patch 100 imports the Flip's full-screen list manager into the lower RGDS panel.
Build and empty-state layout checks passed; see SAVE_STATE_MANAGER.md for the
features and remaining real-state tests. Live deployment changed the frontend
binary only. The original touch library and stage-one Sway/input setup remain.

## Touch handoff test, 2026-11-17

Current DS baseline passed user touch/buttons tests. Live-only test now switches
Sway configurations around runemu.sh instead of relying on per-window mapping.
Backups: /storage/.config/butterflyos-touch-test/*.before. Menu uses identity
calibration, DSI-1 and seat0; game uses the original config plus half-desktop
calibration, DSI-2 and seat1, with primary focus before launch. Menu config must
exclude the baseline exec_always Goodix attachment to seat1. Native DS baseline
and user settings are backed up. Not yet qualified or included by default in an
image. Need pen launch, touch accuracy, button launch, repeated exit/relaunch and
menu return tests.

Correction before physical handoff testing: this Sway has no `seat detach`
command. Do not use the earlier two-seat handoff design. The current live test
uses seat0 exclusively for touch in both modes and removes the baseline seat1
Goodix attach from both configs; a compositor restart cleared stale assignments.
Menu calibration/mapping is identity/DSI-1; game is half-desktop/DSI-2 with top
focus before runemu. Wrapper restores menu config on exit. `tools/test_live_touch_handoff.py`
is the correction tool and expects the existing saved test backup/wrapper.
No image defaults changed. Physical menu/DS regression checks still pending.

Final seat correction: SDL2 Wayland input did not receive touch on seat0. Moving
Goodix exclusively to seat1 (with a clean compositor/frontend restart) restored
menu touch, confirmed by the user. Current menu/game configs both use seat1;
only mapping/calibration changes around launch. Earlier seat0 instructions above
are superseded. DS pen-launch/touch and exit-to-menu regression tests pending.

User confirmed full handoff passes: pen-launched Picross DS, game touch/buttons,
exit and restored menu touch. The wrapper's Sway command responses were successful
and the returned menu had identity calibration / DSI-1 / seat1. Removed the runtime
LD_PRELOAD touch logger and restarted the frontend with the working settings.
Next: confirm drag scrolling and cold boot/repeated launches without logging,
then integrate the tested lifecycle into build packaging (currently live only).

## Top-screen help strip

Both themes now put the existing Select/Shut Down Menu and Start/Main Menu cues
inside a rounded border, with L1/Left first and R1/Right last. Native theme text
keeps the labels crisp; shoulder badges use rendered PNGs because this frontend's
SVG renderer omits SVG text. Live top-screen capture checked spacing/readability.
No controller bindings changed.

## Labeled console grid cards

Added generated high-resolution cards for grouped console/system entries, keeping
the original art and adding a bottom label panel. Selected-item heading remains
above the grid; individual game images and metadata are unchanged. Longer system
names wrap. Both themes resolve the same card assets, retaining their own outer
border styling. Generator: tools/update_console_cards.py; source names come from
the built es_systems.cfg. Original art is retained separately. Embedded image data
avoids librsvg restrictions on parent-directory image references. Live capture
verified Game Boy/GBA/GBC/DS/NES/PICO-8 artwork and labels together.

## Readable text entry

Ported the Flip's dark editable-text treatment to RG DS: input text and the caret
use dark ink against the built-in pale entry box, including the unfocused caret.
Patch 104 compiled successfully and was installed as a live frontend override;
service is active. Physical contrast confirmation pending. Saved for the next
image; the just-flashed full image does not contain this later fix. Runtime live
binary selection is under /run and ends at reboot.

## Grid as the default

Fresh installs now explicitly set GamelistViewStyle=grid. Both ButterflyOS themes
also set defaultView=grid so Auto resolves to Grid. Applied the same settings live;
other layouts remain selectable. This later default correction is for the next
image and is not present in the 20261117T173632Z image that was already flashed.

## First-touch carousel drift

User observed initial lower-screen touches moving the upper carousel before lower
navigation worked. Captured upper carousel displaced from center. Patch 105
routes secondary hit-testing directly to the lower view, excluding SystemView;
records SDL mouse-event window IDs rather than relying on SDL_GetMouseFocus,
which changes to the primary window on touch release. Frontend-only build passed
and was installed live. First-touch/release regression test pending; full image
has not been rebuilt with this fix.

## Lower-screen first-press coordinates

After patch 105 user confirmed no upper carousel movement but noticed an initial
approximately half-second delay. Lower rendering translates by the view's own
position; hit-testing still used mCamera, which updates after goToGameList on the
next frame. Patch 106 uses the same view-position transform as lower rendering,
so the initial touch can hit the displayed grid before the camera update.
Frontend build passed; installed live for first-touch verification. This fixes a
specific coordinate mismatch; physical timing confirmation remains pending.

User validation after patch 106: initial menu touch was fully responsive, with no
perceived delay, and DraStic still worked. Mark first-touch routing/coordinates
and DS regression as passed on the local test device. Include patches 104–106
and the Grid default in the next complete image; no new full rebuild requested.

### 2026-11-18: single input seat after emulator return

This supersedes the earlier seat0/seat1 findings above. The earlier working setup still created two Wayland seats. SDL2 has a single Wayland input record; after renderer teardown/reinitialization, capability events from the seat without touch could leave SDL with zero touch devices. The input trace showed normal touch/click events before launch and no registered touch device after return. Restarting only the frontend restored it.

A clean compositor restart with only seat0 restored touch after SuperDrastic exit. The user confirmed game touch and returned-menu touch, with approximately 0.3 seconds before menu touch responds. The successful trace contains touch and synthetic click events after return. The generator now normalizes both menu/game templates to seat0 and removes duplicate virtual-keyboard attachments; calibration and output mapping are unchanged.

The unsuccessful SDL touch-state experiment was rolled back and is not included in the overlay. Original SDL remains in use. Temporary frontend tracing was removed after evidence collection. The live single-seat test uses a runtime Sway override and does not survive reboot; the generator fix is queued for the next image. Ordinary DraStic and fresh-image regression tests remain required.
