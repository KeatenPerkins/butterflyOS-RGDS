# Blink, Bdex and Bslap on RG DS Plus

The next development image offers the three tools through **Tools → Y Add Tools**.
Select **Add Tools**, refresh the catalog, and add the desired app; it then appears
in normal Tools. The tools are not preinstalled on a fresh card. Downloads come
from the shared public [ButterflyOS-Tools feed](https://github.com/KeatenPerkins/ButterflyOS-Tools).
They share the Flip application's save parsing, protected-write workflows and
ROM-derived sprite caches. No Pokémon games, saves or sprite caches are bundled.
Supported games/languages remain the qualified Gen 1–3 retail releases; this port
does not add DS/Gen 4 support.

## Tools

- **Blink:** protected PC-box copy/trade workflows, supported gifts and native
  events, move/held-item names and sprite refresh.
- **Bdex:** per-generation collection, imports/exports, duplicate filtering,
  inspect/stat graph/acquisition information, trash/restore and sprite refresh.
- **Bslap:** nearby in-game link sessions, Gen 1/2/3 and Time Capsule, using
  dedicated emulator binaries rather than replacing ordinary game emulators.

Menus use the lower display and existing ButterflyOS styling. A selects and B
returns; D-pad navigates. The initial port retains controller navigation; touch
controls for these applications are not yet qualified. Existing renderer output
scaling remains in place, but RG DS external-display behavior needs hardware
qualification.

## Data and web viewer

Save your game normally and exit the emulator before editing or importing a
save. Blink and Bslap retain their session backup locations under
`/storage/.config/butterflyos/`; Bdex collections live under `/storage/bdex`.
A settings reset preserves that collection. Reflashing a card erases its data,
so back it up separately. The ordinary-save backup feature does not back up the
Bdex database; use Bdex's own database backup/restore options.

Bdex → Options → Web Viewer enables the read-only LAN site. Use the address
shown by the app and username **bdex**, with the device's current root/SSH
password. This is separate from Web File Transfer, which uses username root.
The viewer starts only after it is enabled. The site cannot import, export or
delete Pokémon.

## Bslap compatibility boundary

The RG DS packages include dedicated native link runtimes. Normal RetroArch and
normal core selections are unchanged. Local integrity checks remain mandatory;
peer compatibility uses explicitly qualified frontend/core profiles rather than
assuming different devices must have identical executable hashes.

Live Flip ↔ RG DS tests passed Gen 1 trades, Gen 2 trades and battles, and Gen 3
checks across several game families. This is not an exhaustive game/revision/
host-direction matrix. Repeat link regression from the downloaded Bslap package
and qualify the fresh optional-only image. The Flip Add Tools interface and Flip
catalog variants are separate pending work. See POKEMON_APP_PACKAGING.md.

For Gen 3, retain the existing room-exit advice: have one player initiate leaving
and let the other follow the game's prompt. Save in both games after leaving.
A communications failure does not establish whether both saves recorded a trade.

## First rebuilt-image checks

1. Verify all three tiles/artwork, lower-screen placement, A/B controls and exit
   back to Tools with internal and Bluetooth controllers.
2. Blink: identify a real save and matching raw/ZIP ROM, refresh sprites, inspect,
   prepare/cancel and commit one copy using disposable saves.
3. Bdex: import, repeat import without exact duplicates, inspect/filters,
   trash/restore, export, database backup and sprite refresh.
4. Enable the viewer; verify login, images and read-only behavior, then disable it.
5. Bslap: check ROM selection, host lobby, cancellation and clean exit. Complete
   cross-device link tests after the coordinated compatibility update.
6. Reboot and verify collections/settings persist. Qualify sleep and HDMI paths
   separately; do not mark them passed based on desktop fixture tests.

For local Bslap links, Wi-Fi power saving is temporarily disabled on managed
wireless interfaces during the emulator session. Its previous setting is restored
when the session finishes, including handled launch failures. A setting already
off remains off. This does not change lid sleep or a saved network preference.
