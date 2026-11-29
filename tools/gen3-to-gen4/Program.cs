// SPDX-License-Identifier: GPL-3.0-or-later
using PKHeX.Core;
using System.Text.Json;

try
{
    if (args.Length != 2 && args.Length != 6)
        throw new ArgumentException("Use list EMERALD or copy EMERALD BOX SLOT GEN4 OUTPUT (box and slot are one-based).");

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
        throw new InvalidDataException("Expected a raw Gen 4 save or a supported DraStic save.");
    var gen4 = SaveUtil.GetVariantSAV(file[..rawSize]) as SAV4
        ?? throw new InvalidDataException("Expected a Diamond, Pearl, Platinum, HeartGold, or SoulSilver battery save.");
    if (!Gen4ChecksumsValid(gen4, file.AsSpan(0, rawSize)))
        throw new InvalidDataException("Gen 4 save checksums failed.");

    int destination = Enumerable.Range(0, gen4.BoxCount * gen4.BoxSlotCount)
        .FirstOrDefault(index => gen4.GetBoxSlotAtIndex(index / gen4.BoxSlotCount,
            index % gen4.BoxSlotCount).Species == 0, -1);
    if (destination < 0)
        throw new InvalidDataException("No empty Gen 4 PC slot is available.");

    var converted = source.ConvertToPK4();
    int boxNumber = destination / gen4.BoxSlotCount;
    int slotNumber = destination % gen4.BoxSlotCount;
    gen4.SetBoxSlotAtIndex(converted, boxNumber, slotNumber, PKMImportSetting.Skip, PKMImportSetting.Skip);
    byte[] raw = gen4.Write();
    if (gen4 is SAV4HGSS)
    {
        // PKHeX rewrites auxiliary CRCs during export. PC transfers leave those blocks alone.
        foreach (var (offset, length) in HgssAuxiliaryRegions())
            file.AsSpan(offset, length).CopyTo(raw.AsSpan(offset, length));
    }
    var reopened = SaveUtil.GetVariantSAV(raw) as SAV4
        ?? throw new InvalidDataException("Prepared save did not reopen as Gen 4.");
    var stored = reopened.GetBoxSlotAtIndex(boxNumber, slotNumber);
    if (reopened.GetType() != gen4.GetType() || !Gen4ChecksumsValid(reopened, raw) || !stored.Valid ||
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

static IEnumerable<(int Offset, int Length)> HgssAuxiliaryRegions()
{
    // Block offsets and lengths from PKHeX SAV4HGSS, in both 256 KiB partitions.
    (int Offset, int Length)[] blocks =
    [
        (0x23000, 0x2AC0), (0x26000, 0x0BB0), (0x27000, 0x1D60),
        (0x29000, 0x1D60), (0x2B000, 0x1D60), (0x2D000, 0x1D60),
    ];
    foreach (int partition in new[] { 0, 0x40000 })
    foreach (var (offset, length) in blocks)
        yield return (partition + offset, length);
}

static bool Gen4ChecksumsValid(SAV4 save, ReadOnlySpan<byte> raw)
{
    if (save.ChecksumsValid)
        return true;
    if (save is not SAV4HGSS)
        return false;

    // On a validation copy only, treat entirely zero-filled regions like erased regions.
    // The same PKHeX check still verifies both active blocks and populated auxiliary CRCs.
    byte[] validation = raw.ToArray();
    foreach (var (offset, length) in HgssAuxiliaryRegions())
    {
        var block = validation.AsSpan(offset, length);
        if (block.IndexOfAnyExcept((byte)0) < 0)
            block.Fill(0xFF);
    }
    return SaveUtil.GetVariantSAV(validation) is SAV4HGSS { ChecksumsValid: true };
}
