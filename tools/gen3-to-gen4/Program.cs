// SPDX-License-Identifier: GPL-3.0-or-later
using PKHeX.Core;
using System.Text.Json;

try
{
    if (args.Length != 2 && args.Length != 6)
        throw new ArgumentException("Use list EMERALD or copy EMERALD BOX SLOT PLATINUM OUTPUT (box and slot are one-based).");

    var emerald = SaveUtil.GetVariantSAV(File.ReadAllBytes(args[1])) as SAV3E
        ?? throw new InvalidDataException("Expected an Emerald battery save.");
    if (!emerald.ChecksumsValid)
        throw new InvalidDataException("Emerald save checksums failed.");

    if (args[0] == "list" && args.Length == 2)
    {
        for (int box = 0; box < emerald.BoxCount; box++)
        for (int slot = 0; slot < emerald.BoxSlotCount; slot++)
        {
            var pokemon = emerald.GetBoxSlotAtIndex(box, slot);
            if (pokemon.Species != 0 && pokemon.Valid && !pokemon.IsEgg)
                Console.WriteLine(JsonSerializer.Serialize(new { box = box + 1, slot = slot + 1,
                    pokemon.Nickname, pokemon.Species, pokemon.CurrentLevel, pokemon.HeldItem }));
        }
        return 0;
    }

    if (args[0] != "copy" || args.Length != 6 ||
        !int.TryParse(args[2], out int sourceBox) || sourceBox < 1 || sourceBox > emerald.BoxCount ||
        !int.TryParse(args[3], out int sourceSlot) || sourceSlot < 1 || sourceSlot > emerald.BoxSlotCount)
        throw new ArgumentException("Choose a valid Emerald PC box and slot.");

    var source = emerald.GetBoxSlotAtIndex(sourceBox - 1, sourceSlot - 1) as PK3;
    if (source is null || !source.Valid || source.Species == 0 || source.IsEgg)
        throw new InvalidDataException("Choose a valid, hatched Pokémon from an Emerald PC box.");

    const int rawSize = 0x80000;
    byte[] file = File.ReadAllBytes(args[4]);
    if (file.Length != rawSize && (file.Length != rawSize + 122 ||
        !file.AsSpan().EndsWith("|-DESMUME SAVE-|"u8)))
        throw new InvalidDataException("Expected a raw Platinum save or a supported DraStic save.");
    var platinum = SaveUtil.GetVariantSAV(file[..rawSize]) as SAV4Pt
        ?? throw new InvalidDataException("Expected a Platinum battery save.");
    if (!platinum.ChecksumsValid)
        throw new InvalidDataException("Platinum save checksums failed.");

    int destination = Enumerable.Range(0, platinum.BoxCount * platinum.BoxSlotCount)
        .FirstOrDefault(index => platinum.GetBoxSlotAtIndex(index / platinum.BoxSlotCount,
            index % platinum.BoxSlotCount).Species == 0, -1);
    if (destination < 0)
        throw new InvalidDataException("No empty Platinum PC slot is available.");

    var converted = source.ConvertToPK4();
    int boxNumber = destination / platinum.BoxSlotCount;
    int slotNumber = destination % platinum.BoxSlotCount;
    platinum.SetBoxSlotAtIndex(converted, boxNumber, slotNumber, PKMImportSetting.Skip, PKMImportSetting.Skip);
    byte[] raw = platinum.Write();
    var reopened = SaveUtil.GetVariantSAV(raw) as SAV4Pt
        ?? throw new InvalidDataException("Prepared save did not reopen as Platinum.");
    var stored = reopened.GetBoxSlotAtIndex(boxNumber, slotNumber);
    if (!reopened.ChecksumsValid || !stored.Valid ||
        !stored.DecryptedBoxData.SequenceEqual(converted.DecryptedBoxData))
        throw new InvalidDataException("Prepared Pokémon or save failed readback validation.");

    using var output = new FileStream(args[5], FileMode.CreateNew, FileAccess.Write);
    output.Write(raw);
    output.Write(file.AsSpan(rawSize));
    output.Flush(flushToDisk: true);
    Console.WriteLine(JsonSerializer.Serialize(new { box = boxNumber + 1, slot = slotNumber + 1,
        converted.Nickname, converted.Species, converted.CurrentLevel,
        item_before = source.HeldItem, item_after = converted.HeldItem,
        moves_before = source.Moves, moves_after = converted.Moves }));
    return 0;
}
catch (Exception error) when (error is ArgumentException or IOException or InvalidDataException)
{
    Console.Error.WriteLine(error.Message);
    return 1;
}
