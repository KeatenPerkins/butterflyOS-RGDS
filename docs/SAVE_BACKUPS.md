# Automatic save backups

**RG DS+ only.** The original RG DS uses one card. Copy your saves to a computer before reflashing or replacing it.

Enable **Settings → System Settings → Hardware → Automatic Save Backup**.
The feature is **off by default**. Both SD cards must be mounted, writable and
prepared with their normal `roms` directories. No network account is needed.
Disabling it keeps existing backups.

Each card's ordinary saves are backed up to the other physical card under
`ButterflyOS Save Backups/`. OS-card originals are read from the physical
`games-internal/roms` directory, not the currently displayed `/storage/roms`
view. This matters when the second card supplies the active game library.

- Checks about three minutes after enabling/boot, then every five minutes awake.
- Skips files changed within the last two minutes. Save inside the game, exit,
  and leave the device awake about eight minutes for the next eligible check.
- Keeps five versions per save. Identical content does not create extra copies.
- Verifies and flushes each new backup before removing older versions.
- Leaves at least 10% of the destination card's total capacity free; skips rather
  than deleting old backups to make room.
- Preserves saves with the same name on both cards separately, by source UUID.
- Waits if either card is missing, read-only, unprepared or unsupported.
- Does not back up while powered off or suspended, and does not save a running
  game for you.

Supported ordinary-save extensions: `.srm`, `.sav`, `.rtc`, `.eep`, `.fla`, `.sra`,
`.mcr`, `.mcd`, and DS `.dsv`, up to 32 MiB per file. Empty saves, symbolic links,
hidden directories, BIOS and save-state folders are skipped. Save states,
including DS `.dss`, games, artwork and app databases are excluded. Standalone
saves outside the physical card's `roms` tree are not covered.

The service verifies supported ext4/exFAT/FAT32 card partitions and the kernel's
SD-card type, rejecting internal flash and two partitions of the same card.

## Locate and restore a version

```text
ButterflyOS Save Backups/
  source-card-UUID/
    system/additional-folders/Original Game.srm/
      version-number-checksum.backup
```

Each `.backup` file is the original save's bytes, not a ZIP. Sorting filenames
from highest to lowest puts the newest version first.

1. Save/exit the game before restoring anything.
2. Use **Tools → Web File Transfer → All Storage** or the Files browser.
3. Backups of second-card saves are under `/storage/ButterflyOS Save Backups/`.
   Backups of OS-card saves are under
   `/storage/games-external/ButterflyOS Save Backups/`.
4. Choose the source-card UUID, system, original filename and desired version.
5. Keep a separate copy of your current save. Copy the selected backup back into
   the original save directory and rename it to the exact original filename and
   extension, replacing the current save only when you intend to roll back.
6. Launch the game using its ordinary in-game save. Loading an older save state
   can restore a different state of progress, depending on the emulator.

Files normally keeps both when pasting: move/rename the current save aside before
renaming the backup to its original name. There is no automatic restore or
"most recent card wins" merge. Keep important saves on a PC too; two cards in
one device do not protect against losing the device or formatting both cards.

## Live qualification

Sixteen isolated safety tests passed. A second test used both real SD cards with
uniquely named disposable fixtures only: bidirectional verification, duplicate
name isolation, deduplication, five-version retention and DS ordinary saves
passed. Fixtures were removed without changing real saves. Temporary systemd
units verified disabled skipping and repeated execution after enabling. The
production feature remains off for user opt-in testing.
