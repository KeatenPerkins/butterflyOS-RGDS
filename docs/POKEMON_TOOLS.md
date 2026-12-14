# Blink, Bdex and Bslap on RG DS Plus

Open **Tools → Y Add Tools** and select an app in **Manage Tools**. After
installation it appears in the normal **Tools** menu. The optional apps come
from the public [ButterflyOS-Tools feed](https://github.com/KeatenPerkins/ButterflyOS-Tools).
Bring your own supported retail games and ordinary in-game saves.

- [**Blink**](BLINK.md) copies and swaps boxed Pokémon between local saves and
  offers supported gifts and events. The guide follows a Pokémon from Blue
  through Crystal and Emerald into Platinum.
- [**Bdex**](BDEX.md) builds a browsable collection from your saves, with
  sprites, stat graphs, Where to Find information, and compatible exports.
- [**Bslap**](BSLAP.md) opens nearby in-game link sessions for Gen 1–4 and
  Time Capsule. **Gen 5 multiplayer is experimental.**
- **PokéDaisy** shows Pokémon game information on the lower display. Testing
  for this preview covers Generations 1–3.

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

Bslap uses dedicated link runtimes. Cross-device tests between the Miyoo Flip
and RG DS Plus covered Gen 1 trading, Gen 2 trading and battling, and several
Gen 3 game pairings. Use matching supported releases of Bslap on both devices.
Gen 4 and experimental Gen 5 multiplayer are RG DS Plus features.

For Gen 3, have one player initiate leaving and let the other follow the
game's prompt. Save in both games after leaving. If communication fails, check
both saves to see whether the trade was recorded.

Bslap temporarily disables Wi-Fi power saving on managed wireless interfaces
during a link session and restores the previous setting when it finishes.


## PokéDaisy EV editor

On RG DS Plus, open **Tools → PokéDaisy → Edit EVs**. The editor is the first
entry in the game library. Choose Gen 3, 4, or 5, then choose the save by its
trainer name and filename. Use the touch sliders to edit EVs for a party or
PC Box Pokémon. **Apply** checks the limits and keeps an original backup
beside the save. Close the game before editing. If the editor cannot verify
a Pokémon’s party stats, move that Pokémon to a PC Box and save in-game first.


### Reusable TMs

While playing a supported Gen 1, 2, or 3 game in PokéDaisy, open
**Settings → Cheats → Reusable TMs**. The toggle keeps the TM in the bag
after you teach its move. It starts off for a fresh configuration and applies
only while playing in PokéDaisy. The app checks the loaded ROM before showing
the toggle and applies changes in memory.

The verified Gen 1 and 2 releases are English Red, Blue, Yellow, Gold, Silver,
and Crystal Rev A. Gen 3 support covers compatible Ruby, Sapphire, Emerald,
FireRed, and LeafGreen ROMs. Gen 5 games already retain TMs in normal gameplay.
