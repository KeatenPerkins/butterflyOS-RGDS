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

## GB palette parity with the Flip — queued

Read the user's Flip live: Blue and Red had legacy per-game Special 3 selections,
and its current Gambatte options were colorization=internal, palette=Special 3.
The RG DS Plus now seeds gb.renderer.colorization=Special 3 only when no existing
GB/global palette key is present. GBC games retain native color rendering.

Ported the Flip's literal-key lookup and option preservation: game selection takes
priority over system selection, canonical and legacy keys work, unrelated options
remain intact, and the invalid literal GAMBATTECONF file check is corrected. The
menu reads canonical keys with legacy fallback, inherits system selection, writes
canonical keys on changes, and avoids creating an unchanged per-game override.
Seven isolated launcher tests passed, and the frontend compiled. The live default
and setsettings script are applied; RetroArch acknowledged internal/Special 3 and
the running Blue game previews the palette. The frontend menu update is staged
but must be activated after the game closes. Bslap's existing Special 3 policy is
unchanged; Bslap itself is not ported to this device yet.

### Invisible pointer during game transitions

Queued a transparent Xcursor theme for the RG DS dual-menu session, including
both compositor fallback and SDL clients. The lower-screen game panel also hides
its SDL cursor explicitly. Applied the theme live to the menu and game touch
configurations and restarted the idle frontend. Sway accepted the theme; the
asset loaded with libXcursor, and the panel passed Python compilation. Touch
mapping and input devices are unchanged. Visual game-exit confirmation remains
with the local test device; this does not require a full image rebuild to test.

### Game panel exit confirmation

Fixed stacked exit confirmations: the panel's second tap now sends two separated
quit presses to satisfy RetroArch's existing double-press safeguard. The second
press is sent only while the original game process remains alive. Controller
confirmation settings remain unchanged. Verified that the first tap sends no
command and the second queues the quit pair with a 150 ms gap. Installed live;
ready for a two-tap check on the next game launch.

The game panel now returns keyboard focus to the running RetroArch window after
its first draw, in addition to after touch release. The live launch had left
neither client focused, triggering RetroArch's existing pause-when-inactive
setting. Explicitly focusing the running game resumed it; that setting remains
enabled. Installed the startup handoff for the next launch.

### SuperDrastic controller parity — ready for hardware testing

Built and installed an opt-in local controller-command bridge, SDL gamepad
normalization, saved Bluetooth M-button support and matching core shortcuts.
See SUPERDRASTIC_TESTING.md for mappings and remaining checks. Rollback copies
were taken before installation; no saves or states were changed by installation.

### Files browser — live test

Added a dual-screen touch/controller file browser behind the existing File
Manager tile. Supports copy, move, rename, new folders, collision-safe paste,
cancellation and recoverable Trash deletion. Eight file-operation tests passed
locally and on disposable fixtures on the device's SD card. Both screens were
captured and checked. Pen/controller qualification remains with the user. This
implementation uses Python/SDL and does not copy BananaOS UI code.

The first standalone Files preview allowed the frontend's enabled background
controller input to navigate Tools underneath it. Relaunched through the native
EmulationStation /launch endpoint instead; the frontend now waits for the tool
normally. Added explicit bottom-window focus after the first draw, repaint on
SDL window events, and a confirmation before B closes Files from the Cards page.
Verified both Files windows visible and the lower window focused on the device.

The user confirmed Files works after fixing the native launch path and initial
focus. Added the supplied `files.png` unchanged as the File Manager Tools icon,
including live metadata and the next-build modules asset. The source PNG is
1024×1536 RGBA with transparency. Its tile refresh is pending return from Files.

Updated the live File Manager artwork through the frontend's media API after its
cached metadata overwrote an earlier direct XML edit. The media endpoint now
serves bytes identical to the supplied PNG. The next-build gamelist already
points to the packaged artwork.

### Automatic Tools captions

Added a Tools-specific grid theme with a bordered name strip under each app's
artwork. Captions use the menu metadata rather than baked text, so future apps
inherit the same layout. The selected full title remains above the grid. Both
standard and White variants include the same proportional layout; White uses a
white caption border. XML/SVG parsing passed and both theme variants are installed
live. Visual approval of the Tools grid remains with the user.

Corrected Tools theme inheritance to use the loader's required `./../` path
syntax. The initial `../` include silently failed, causing default styling and a
missing Tools carousel image. Also moved the caption frame behind the icon so
its coordinates use the tile bounds rather than each icon's aspect ratio.
Captured the actual Tools page: ButterflyOS styling, Tools icon, selected title
and caption borders are now present. Both source variants carry these fixes.

### Flip tool artwork audit

Compared existing RG DS Tools entries against custom PNG metadata in the Flip
repository. Imported the matching PortMaster ship artwork into the image overlay
and updated its live frontend metadata via the media API. Verified served bytes
match the source PNG. Other reusable artwork is recorded in TOOL_ARTWORK.md for
future tool ports; device-specific Miyoo boot/recovery tools were not imported.

### Flip-style Web File Transfer

Ported the Flip landing page and authenticated browser shell, and added Network
Settings rows for Set SSH Password, Web File Transfer and Web Address. Music and
Videos map to the existing RG DS Media library. Retained the pinned server's
AArch64 checksum. The frontend compiled; isolated device tests passed anonymous
and wrong-password rejection, authenticated upload/download and the production
service default-password guard. Installed live; transfers remain off until the
user chooses a non-default password. See WEB_FILE_TRANSFER.md.

### Web File Transfer tool

Added a native Tools → Web File Transfer page sharing password and service
controls with Network Settings. The switch reads actual service status and
reports failed changes. Setting/replacing the root password uses the same
immediate apply path; no separate web account is created. Closing the tool leaves
the chosen server state intact. The menu compiled successfully and the native
module entry/icon are installed live. The user changed the device password and
enabled the transfer server; both were observed active before installation, and
the service was preserved during the menu restart.

The new Tools entry was opened through the native frontend launch path and its
lower-screen layout captured. The password row, actual running switch, web
address, root-login guidance and SSH-password notice all fit. Updated both the
landing-page instructions and documentation to use Tools as the primary entry
point, retaining Network Settings as an alternative.

Replaced the temporary Web File Transfer tool icon with the user's
`webTransfer.png`, unchanged. Updated the next-build module metadata and live
frontend media entry; served image bytes match the supplied PNG.

### Advanced emulator Tools

Added Advanced Mode under System Settings, defaulting off via the persistent
system configuration. Normal mode filters direct `Start …` emulator launchers;
PortMaster, ScummVM, its scanner and non-emulator utilities remain visible.
Changing the toggle refreshes only the Tools view when settings are saved, with
no script moves or metadata hiding. The frontend built successfully; 27 compiled
predicate/catalog checks passed. Installed live and verified the default is off.
User qualification of toggling both ways remains. See ADVANCED_MODE.md.

### Advanced-only setup shortcut and Flip scraper parity

Restricted the manual Welcome & Setup menu row to Advanced Mode. Kept main.cpp's
pending-marker/completion checks and direct first-boot wizard call unchanged.
Advanced Mode now refreshes the parent Settings menu when saved.

Ported the Flip's RetroArch Thumbnails fallback and private ScreenScraper header
generator, and copied the developer JSON only into ignored local build configs
with mode 0600. No personal scraper login was saved on the inspected Flip device.
Applied its provider/box-art/no-video defaults to the test device. A read-only
ScreenScraper API request succeeded and returned parsed system entries. The
frontend rebuilt and was installed live; the existing web-transfer service stayed
active. No fresh-boot wizard simulation or actual game scrape was performed.

### Automatic ordinary-save backup

Ported the Flip backup engine as a separate package and adapted physical ROM
roots, dynamic SD device indexes (the inserted card is mmcblk2), and SD-versus-
internal-flash validation. Added DS .dsv saves. Settings → System Settings →
Hardware exposes an opt-in toggle. Five verified versions, a 10% free-space floor,
quiet-file checks and separate source UUIDs are retained.

Sixteen isolated safety tests passed. Tests on both real SD cards using only
uniquely named disposable saves passed bidirectional copy, same-name isolation,
deduplication, retention and DS backup; fixtures were removed. Temporary units
verified disabled skipping and repeat scheduling. Production remains off.
See SAVE_BACKUPS.md for timing, coverage and manual restoration.

The save-backup menu build passed and was installed live. The timer is registered
for boot, but the production enable marker remains absent (off by default).
No real saves were scanned or copied during fixture qualification.

### Pokémon application packages

Extracted Blink, Bdex and Bslap into a dedicated package with shared save/sprite
code, native pksav helper, original tool artwork and Bdex web assets. No Flip
bootloader, recovery, battery or lid scripts are included. Menus target the lower
screen with Nintendo-position A/B controls and compositor focus after drawing.
Bdex collections survive the settings-reset path.

Built isolated AArch64 Bslap frontend/gpSP/Gambatte dependencies using pinned
source revisions and the RG DS toolchain. Ordinary RetroArch is untouched.
Backend hashes enforce local integrity and currently restrict peers to the same
RG DS backend; Flip compatibility is deliberately not claimed yet.

Desktop checks passed: 74 Bdex/native-fixture tests across all three generations;
180 Gen 1 gift/save reloads; 5,824 Gen 2 gift/family/box cases; six Gen 3 egg/save
checks; 48 raw/ZIP gift comparisons; sprite refresh/damaged-cache repair across
all three generations; and the web, acquisition, inspector, discovery and link
protocol regressions. A native host build of the same helper was used for save
fixtures; target binaries were separately cross-compiled. Fixture checks do not
qualify real-device controls, sleep, HDMI or cross-device link sessions.
See POKEMON_TOOLS.md for the rebuilt-image checks and current limitations.

### Live Blink save-list correction after image testing

User confirmed sprites and save-to-save copy/trade. Event code was present, but
bind-mounted card aliases listed each save twice, pushing gift/event groups below
the visible rows. Save discovery now prefers physical card roots and deduplicates
by device/inode, retaining independent files even when their content is identical.
Long lists show a scroll thumb and selected/total counter. Added alias and event
menu regressions; installed as a live bind mount for the next app launch. Include
this source change in the next image; the current flash does not persist it after
reboot.

### Cross-device Game Boy link preparation

Flip test device reported native RetroArch SHA f95230555c30c497e9f60c94090063f2fef4363c64b988b87133e9bff09e42c4
and Gambatte SHA bb25c333e13fa92565f8c79699bf704709dcea1810f00a57361f3356a1b79ba2.
Matching local package files were staged privately on RG DS, together with six
older FFmpeg libraries required by that frontend. The isolated frontend loads
successfully; normal system RetroArch/libraries and the Gen 3 gate are unchanged.

Added a Game Boy Netpacket identity derived from the exact frontend/core hashes,
independent of unrelated GBA binaries. Local core/frontend/private-library hashes
remain mandatory. SameBoy fallback keeps its original frontend and gate.
Protocol and identity regressions pass. RG DS live identity is
bslap-gb-netpacket-v1-f8c82f51fad6f2fe8aac54b9.

Both test devices now have the matching launcher update. Local runtime integrity
checks pass and both report the same Game Boy identity. Real host discovery,
trade/battle and save/reload checks remain pending. No cross-device link
qualification is claimed. These are live test mounts; no new image has been built
with the private runtime bundle.

### First cross-device game results

User reports Gen 1 trading works and the traded Pokemon persist after a reset.
RG DS Netplay notifications look glitchy and audio stutters; cause unqualified,
polish deferred by user. Gen 2 Crystal-host/Gold-join stalls at room entry: first
Crystal stalled while Gold entered, then a retry reversed the stalled side.
Both maintain their network connection, matching frontend/core hashes and session
token. Bounded traces show live request/reply exchanges followed by asymmetric
in-game handshake completion, with no recorded serial-byte timeout.

Flip Wi-Fi power saving was on; RG DS was off. Temporarily disabled it on Flip
for an unchanged-core retry. Initial five-ping RG DS→Flip RTT was 5.4–41.3 ms
(average 14.1); Flip→RG DS 5.4–12.3 ms (average 7.9). These small samples do not
establish cause. Power-saving restoration and follow-up game result remain pending;
no permanent radio-policy change has been implemented.

### Session-only Bslap Wi-Fi power saving

User confirmed Gen 2 trade/persistence and battle with Flip Wi-Fi power saving
off. Added managed-interface power-save snapshot/off/restore around each emulator
session, covering all generations. Interfaces already off stay off; restoration
runs on normal completion or exceptions. Missing iw/unsupported drivers do not
prevent wired links; failures are logged. No persistent OS setting is changed.
Five focused lifecycle checks and 33 link/identity regressions pass. Installed the
script on both test devices for their next Bslap app launch. Existing games were
left running, so real session restoration verification remains pending. The Flip
still has the manual temporary off setting from the earlier diagnostic test.

### Native Gen 3 cross-device profile prepared

Audited the installed Flip ARM32 and RG DS AArch64 gpSP builds: serial_proto.c,
serial.c, serial.h, common.h, gpsp_config.h and libretro/libretro.c are byte-identical.
The patched Pokemon MPK1 protocol uses fixed-width network-order packet fields;
the frontend Netpacket negotiation source is also identical and negotiates the
core's protocol string independently of its compiled library version. Audit
hashes are saved in builds/cross-device-bslap-gen1/gen3-source-audit.json outside
this repository.

Added a test profile for exactly the two checksum-pinned frontend/core pairs,
not a wildcard source-version allowance. Unknown pairs retain their previous
backend gate. Local integrity checks remain. The GBA launch now explicitly selects
the verified core path. Both live devices accept the shared profile
bslap-gba-mpk1-5819380-bfplain1-v1; no ARM32 libraries, drivers or kernel changes
were added to RG DS. Gen 1/2 identities are unchanged. Identity/discovery, protocol
and Wi-Fi lifecycle regressions pass. Real Gen 3 trade/battle/save qualification
is pending. Relaunch Bslap on both test devices before testing.

First Gen 3 attempt used Emerald host and FireRed join, rather than the proposed
Ruby/Emerald pair. Both frontends established Netpacket connections with 27–40 ms
reported ping. Captures show FireRed's "I'm awfully sorry" cross-region trade
refusal and Emerald's "other TRAINER is not ready" response. The matching
pokefirered cable_club.inc script routes LINKUP_PLAYER_NOT_READY to the
NotSetUpForFarAwayRegion text. Treat this as a game eligibility test issue before
attributing it to the cross-architecture backend; retry Ruby/Emerald first.

### Cross-device link testing accepted

User reports successful Gen 3 testing across Ruby/Sapphire, Ruby/Emerald and
Ruby/FireRed and considers this round sufficient. Cross-device Gen 1 trading and
post-reset trade persistence passed earlier; Gen 2 trading, persistence and battle
passed after the temporary Flip Wi-Fi power-saving change. The new Bslap launcher
scopes power-save off/restore to emulator sessions. This is user-accepted live
qualification, not an exhaustive all-ROM/revision/host-direction matrix. A fresh
cross-device Time Capsule test and real power-saving restoration observation are
not recorded in this round.

Retain RG DS notification rendering and audio stutter as deferred polish. The
FireRed/Emerald trade refusal observed earlier was a game eligibility restriction;
it does not qualify that save for cross-region trading. The runtime profile and
Wi-Fi changes remain local source/live mounts; no rebuilt image or release with
these post-flash changes has been produced yet.

## Live downloadable Btools prototype — 2026-11-20

Added the shared `butterflyos-apps` installer, signed catalog/package builders and
a native Installed/Downloads manager reached with Y in Tools. Compiled the native
frontend and loaded it reversibly on the local RG DS development device. The Flip
download UI is not changed. No new full image, upload or public feed was created.

Host checks passed: 14 installer cases (including interruptions, tampering,
rollback, active-app locks, unsafe archive/state paths and preservation), package
relocation/compilation, plus the existing save-alias, cross-identity and Wi-Fi
session tests. On-device signed installation passed for all three apps; each
bundle parsed an existing save with its own helper. Packaged Bslap validated its
private GB/GBA runtimes and reported the previously qualified link identities.
The running Bdex web viewer prevented removal as intended. Hands-on native menu
review and links from the downloaded app remain pending.

Local test artifacts are under `builds/btools-test/` (ignored). Device staging is
`/storage/.config/butterflyos-tests/app-manager/`; the test HTTP service listens
only on loopback. Production config has no catalog URL and HTTP testing disabled.
Existing bundled apps remain fallback copies during this transition. Live menu
and theme bind mounts clear at reboot; temporary launcher scripts and downloaded
app state persist on the development SD. Original launchers are backed up under
that staging directory. A runtime-only web-service override routes the viewer
through the same app lock.

### Add Tools interface refinement

Renamed the Tools Y hint to Add Tools in both themes. The manager now has
Installed / Add Tools tabs, larger icon/description/status rows, and bottom
L1 Installed / Back / Add Tools R1 buttons. Physical mapped shoulders select the
corresponding tab; Back returns to Tools. Native frontend compilation passed.
Catalog artwork downloads are separately authenticated by signed SHA-256 metadata;
15 installer cases and the package relocation check passed. The updated frontend
and catalog are loaded on the local development device without a full rebuild.

### Remove Tool

Installed app menus now offer Remove Tool, including tools bundled in this test
image. Removal deletes downloaded versions and their launcher/managed metadata,
preserves app data, and records bundled tools as removed rather than silently
falling back to them. Reinstallation clears that marker; startup sync reapplies
removal state. Active app/web-viewer locks still block removal. The host installer
suite now passes 17 cases including bundled removal/re-add and unrelated-tool
preservation. Native compilation and an isolated on-device install/remove/re-add check passed. The revised menu is loaded live for hands-on testing.

### Next image: Btools are optional-only

Removed the Pokémon app dependency from the base theme and installer, removed
the default Btool launcher/metadata entries, and emptied the bundled-app profile.
Kept the shared SDL/font libraries and a safely inactive web-viewer service in
the base installer package. A post-build staging-tree check rejects preinstalled
Btools or their dedicated link runtimes. Package-install fixtures, default module
metadata checks, and installer/package tests pass. The current live device is
unchanged. A complete optional-only image has not been built; the permanent
public catalog URL is still required before testing that image's download flow.

### Public tools feed — published with user approval

Created `KeatenPerkins/ButterflyOS-Tools` as a public tools-only repository and
published `btools-20261120.1` (apps 0.1.2, catalog sequence 4). Included app ZIPs,
icons, signed catalog, SHA256SUMS and a corresponding-source archive with pinned
upstream archives, patches, configuration records and complete license texts.
No ROMs, player saves, signing keys or RG DS OS image were published. The RG DS
OS repository was checked and remains private.

The draft-tag API lookup returned 404; a following shell command published the
release before upload comparison completed. The complete published asset list,
all sizes and GitHub SHA-256 digests were subsequently verified against the local
candidate. For future publishing use the releases list/ID to inspect a draft and
keep verification and publication dependent, with failure stopping publication.

The live RG DS now uses the anonymous public HTTPS feed with local HTTP testing
disabled. Public catalog verification and Blink 0.1.2 download/install passed;
its native helper inspected an existing save successfully. Existing downloaded
versions remain available for rollback. Main image config uses the same feed.
The public repository currently offers RG DS variants only; a fresh optional-only
image and downloaded Bslap link regression remain pending.

Release preparation and upload-verification records are under ignored
`builds/btools-feed-20261120/`. The private signing key remains only in ignored
`.config/btools-signing/` with mode 0600.


### RG DS Plus and Flip mixed-link retest

RG DS Bslap 0.1.4 used the Flip 0.1.2 Game Boy link binaries in its private
runtime. The user confirmed Gen 1, Gen 2 and Time Capsule passed. The RG DS
showed a malformed notification overlay, and the Flip displayed launch output
before gameplay. The next Bslap source updates suppress RG DS session OSD and
retain Flip launch output in the Bslap session log. Both presentation changes
still need live verification.
