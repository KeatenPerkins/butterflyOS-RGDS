# Blink, Bdex and Bslap on RG DS Plus

The next development image offers the three tools through **Tools → Y Add Tools**.
Select **Add Tools**, refresh the catalog, and add the desired app; it then appears
in normal Tools. The tools are not preinstalled on a fresh card. Downloads come
from the shared public [ButterflyOS-Tools feed](https://github.com/KeatenPerkins/ButterflyOS-Tools).
They share the Flip application's save parsing, protected-write workflows and
ROM-derived sprite caches. No Pokémon games, saves or sprite caches are bundled.
The shared save tools support qualified Gen 1–3 retail releases. Blink on RG DS
also has development support for English Gen 4 Mystery Gifts.

## Tools

- **Blink:** local PC-box copies and swaps between saves on the same device, supported gifts and native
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

## Experimental Gen 5 multiplayer in Bslap

Choose **Gen 5 (Experimental)** from Host or Join. The menu lists Black, White,
Black 2, and White 2. Union Room trading was tested with Black 2 on RG DS Plus
and White on a PC. Wi-Fi trades may slow down or encounter a communication
error. The same pair held roughly 60 FPS during the wired comparison.

## Gen 4 and Gen 5 save-to-save copy and trade in Blink

Save in-game and exit the emulator. Open **Blink → Local Transfer → Gen 4 or Gen 5 →
Copy Pokémon**. Select the source save, PC box, and Pokémon, then a second save
and destination box. Blink uses the first empty slot and backs up the
destination before writing. The source Pokémon stays in its box.

Both saves need matching English retail ROMs from the same generation. Blink
supports all game pairings within that generation and rejects Pokémon forms
or held items that the receiving game cannot represent.

Use **Trade Pokémon** to swap two boxed Pokémon between compatible saves.
Blink backs up both saves and offers each eligible trade evolution before
confirmation. An evolution consumes its required held item. Player-assigned
nicknames are kept. Default English names are updated to the evolved species.

## Gen 4 to Gen 5 copy in Blink

Choose **Gen 4 → Gen 5** in the **Local Transfer** menu. Choose a boxed Pokémon and a destination Gen 5
save. Blink keeps the Gen 4 original and backs up the Gen 5 save. Equivalent
holdable items are preserved. The confirmation shows when a held item has no
holdable Gen 5 equivalent.

## Gen 4 Mystery Gifts in Blink

Save in-game and exit the emulator. Open **Local Transfer → Gen 4 → Gifts and Events**,
then choose the game and battery save.
**Pokémon Gifts** lists standalone distributions for English Diamond, Pearl, Platinum,
HeartGold and SoulSilver. **Events** contains encounter unlocks.

Supply the matching archived English Wonder Card as a `.wc4` file. If Blink
needs the card, it displays the exact filename under
`/storage/.config/butterflyos/blink/gen4/`. Blink checks the card, backs up the
original save when committing, and queues the gift for the in-game deliveryman.
Alternate distributions with the same Wonder Card ID share the game's receipt
flag, so choose one variant per save.

Diamond and Pearl support standalone Pokémon gifts. The standalone gift
catalog passed automated save checks.

## Gen 5 Mystery Gifts in Blink

Save in-game and exit the emulator. Open **Blink → Local Transfer → Gen 5 →
Gifts and Events** and choose an English Black, White, Black 2, or White 2 battery save. Blink
lists the gifts compatible with that game. The catalog includes Pokémon and
egg distributions from the English Wonder Card archive.

Put the selected archived `.pgf` file under
`/storage/.config/butterflyos/blink/gen5/` using the filename shown by Blink.
Blink verifies the card and backs up the save before committing. Load the
in-game save to claim the gift from the deliveryman in a Pokémon Center.
Variants with the same Wonder Card ID share the game's receipt flag.

Black and White also offer Liberty Pass. Use `liberty-pass.pgf` for that card.
After claiming the pass, take the boat from Castelia City to Liberty Garden
when the story allows.

## Gen 4 and Gen 5 collections in Bdex

Choose **Gen 4** or **Gen 5**, then **Import**. Keep the English retail `.nds`
ROM and matching `.dsv`, `.sav`, or `.srm` battery save under the Nintendo DS
ROM directory. Save in-game and exit the emulator before importing. Bdex can
archive the full party and all PC boxes, or just the Pokémon you mark.

The DS collections have separate databases under `/storage/bdex/gen4` and
`/storage/bdex/gen5`. Both include species names, type filters, copy counts,
inspection, Trash, backups, and the read-only web viewer. Gen 4 and 5 read front
sprites from local ROMs and export to an empty PC slot in any supported game in the same
generation, subject to the receiving game’s Pokémon form and item limits. DS acquisition hints are pending. The English metadata
and DS format references are from [PKHeX](https://github.com/kwsch/PKHeX/tree/a5311f9f55a84376fd2e2499b25d9fb9640d9f2d).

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
