# Original RG DS and RG DS+ tool compatibility

The original RG DS Stable image reads the signed catalog at the existing `rgds-family-preview-1` release on ButterflyOS-Tools. Keep that URL available for installed devices. The Plus and Flip continue to read the production catalog. Check both feeds when publishing fixes. The original launches Bwitch 0.1.1 with native 640 × 480 text.

## Routing

Use one AArch64 archive per tool for both models. The signed variant and manifest both declare `platforms = ["rgds-plus", "rgds"]` in that order. The singular `platform = "rgds-plus"` keeps shipped Plus installers compatible. The launcher passes the actual profile through `BTOOLS_PLATFORM`. The original requires the updated installer. Keep Flip variants intact.

For private builds, run `btube-original.py BTUBE_WORK_DIR STAGING/btube` with the output directory created first. Run `lab-tools.py STAGING/feed CATALOG_JSON RELEASE_ZIPS...` against verified catalog 37 inputs in a separate directory. Sign the local feed with the lab key. Run `test-shared.py STAGING/feed PATH_TO_SHIPPED_BTOOLS` to exercise both profiles and the previous Plus installer. Most adapters retain upstream release numbers. Bwitch uses 0.1.1. Bump versions and merge Flip entries before publishing.

Btube uses one native renderer with a compact mode for 640×480. Only the original selects the second Goodix controller by bus address and uses the higher memory ceiling. The Plus keeps the previous 1024×768 rendering path. Bslap Gen 4/5 remains Plus-only until original-model link testing.

## Layout

The original's Sway outputs measured DSI-2 at (0,0) and DSI-1 at (640,0), each 640×480. Read primary and secondary roles from ButterflyOS and query the current output rectangles. Fullscreen each window on its named output, then measure its renderer. Do not assume a horizontal arrangement inside private compositors. Use logical coordinates for layout. Rasterize text at the output density. SDL renderer logical mouse coordinates already account for scaling. Convert raw touch once, relative to the correct panel, rejecting touches outside its viewport. Recheck on wake.

| Tool | First checks |
|---|---|
| Blink, Bdex, Bslap | Shared 640×480 UI already measures renderer size. Replace 1024×768 window defaults and separate artwork window coordinates in butterflyos-save-trade-sdl.py. Verify focus and return to Tools. Bslap also has a Plus-specific DS gate in bslap_gen4.py and separate link runtimes. |
| PokéDaisy | Test existing executable first. The Linux frontend measures renderer size. EV editor uses 320×240 logical space. Check party, bag, map, EV sliders and game-to-menu return. |
| Bdraw | Remove Plus-only startup restriction only for verified dual-screen profiles. Keep saved canvas dimensions unchanged. Verify strokes at corners and center, including after load. |
| Bwitch | Preserve the logical 1024×768 controls. Test smaller text, keyboard, playback window and focus. Stream quality is separate from panel resolution. |
| Btube | Review private sway.conf, screen.py, native btdeck and pointer mapping together. The 768 vertical offset and fixed deck protocol need separate testing. |
| BananaDS | 256×192 per panel. Check pause font oversampling, pen accuracy, second stick and resume. Test Bslap separately. |
| Butterfly3DS, MD Companion | Test graphics handoff and automatic desktop recovery first. Peel uses 640×480 menu coordinates. MD Companion uses DRM panels directly. Validate speakers and physical inputs on both. |

For each package test install, launch, control mapping, both screens, suspend, exit, removal and data retention. Use disposable save copies. Check emulator fallback after removal. Repeat on Plus before promoting a shared change. For Bslap include real links to Plus and Flip for supported generations.

## Original device test results, 2026-12-29

These tests use a private signed catalog on Lab 01. The public feed is unchanged. A temporary Panfrost module and two emulator launcher bind mounts are active only until reboot. The production launcher must use the normal store and lock paths. The private Btube and MD Companion launchers use lab-only locks and must be repackaged before release.

| Package | Verified on the original | Still to verify |
|---|---|---|
| Blink and Bdex | Both interfaces passed user review. Fresh Bdex initialization and integrity check passed after interrupted setup was fixed. | Backups and transfers with disposable saves |
| Bslap | Menu, Gen 1–3 detection and backend integrity | Live links, DS multiplayer |
| PokéDaisy 1.7.205 | User confirmed gameplay from Tools | Updated HUD defaults in the next package |
| Bdraw 0.2.0 | User confirmed drawing works | Cross-model PNG round trip |
| Bwitch 0.1.0 | Channel screen and keyboard | Playback and account linking |
| Btube 1.0.1 | Playback and exit passed after the temporary GPU fix | Higher memory ceiling on relaunch, cold boot |
| BananaDS 1.0.0 | Installed executable booted Platinum with both 640×480 windows and a controller. | Stylus alignment, menu, in-game save and exit |
| Butterfly3DS 0.3.4 | Installed Peel ran the bundled probe, detected both panels and touch devices, then restored Mali and ES on service stop. | Retail game, touch, user-initiated exit |
| MD Companion 0.71.0 | Launcher detected original hardware, two panels and both touch inputs. Stopping the service restored Mali and ES. | Sonic 2 lower panel, controls, in-app exit |

For DS and 3DS, confirm the running executable is under the installed package directory. After removing the update, verify the OS launches the bundled executable with the same game and retains the save. Use the normal Games and Tools menus for manual testing. Launching an interactive tool outside EmulationStation can leave the game list receiving the same button presses.

### Follow-up on the original RG DS

The tester confirmed the BananaDS, Butterfly3DS and MD Companion checks above. Platinum, Alpha Sapphire and Sonic 2 were present and checksum verified. Alpha Sapphire reached 60.1 emulated FPS over the second 600-frame startup interval. This is not a gameplay benchmark. All three returned to the menu during the automated checks.

A clean Lab 02 flash still needs a private install step. The production catalog remains disabled on this model. Use the normal store paths when building fresh-install packages, including Btube and MD Companion locks. Do not deploy the Lab 01 bind mounts or its private signing key to an image.
