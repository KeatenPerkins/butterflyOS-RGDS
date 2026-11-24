#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Prepare an English Gen 4 test save with an archived Mystery Gift."""

import argparse
from binascii import crc_hqx
import hashlib
from itertools import permutations
from pathlib import Path
import struct


SAVE_SIZE = 0x80000
DSV_FOOTER_SIZE = 122
DSV_MAGIC = b"|-DESMUME SAVE-|"
PARTITION_SIZE = SAVE_SIZE // 2
GENERAL_SIZE = 0xCF2C
STORAGE_SIZE = 0x121E4
FOOTER = struct.Struct("<IIIIHH")
MAGIC = 0x20060623
MYSTERY = 0xB4C0
GIFT_SIZE = 0x104
CARD_SIZE = 0x358
# Card payloads are user-supplied. See Project Pokémon EventsGallery.
# Movie Arceus and Pikachu-colored Pichu were originally delivered to
# Diamond/Pearl/Platinum and traded into Johto. Blink queues them locally.
EVENTS = {
    'member-card': ('Member Card', 'Darkrai', 18, 8, 'platinum',
        '83235f12adef400b57e7746fe0c33baf1d8715c12ad1aa1348ea4e88b988072d'),
    'oaks-letter': ("Oak's Letter", 'Shaymin', 20, 9, 'platinum',
        '667761c20ac0506280274af677d25b30b909475ec9d0fd58d4725c6bfe14de7f'),
    'secret-key': ('Secret Key', 'Rotom’s appliance room', 17, 12, 'platinum',
        'd49751977a53aef547fe5dc3fa890b611b151134e9f840d5f7d5c2395b610b7e'),
    'azure-flute': ('Azure Flute', 'Arceus (unreleased event)', 1, 10, 'platinum',
        '4e712a4b11301394ec7055cdf79809530cea0ebbeac7cc339d3f1d2e75a36909'),
    'enigma-stone': ('Enigma Stone', 'Latios / Latias in Pewter City', 54, 3, 'hgss',
        '3430a2ca1ae03b22da4bc93fc412e37e7b99e47cf36a78162c3e6186c6c3551d'),
    'celebi': ('Event Celebi', 'Giovanni at Ilex Forest', 62, 1, 'hgss',
        '1b5d9e4aae0d77312e0ea390b391c2461e849411441801986d72a796f7445bcb'),
    'arceus': ('Event Arceus', 'Sinjoh Ruins', 19, 1, 'hgss',
        '2a2ce64b93316fb2d440f2f29b290e3bb5ae79fe19c396f71eab2cc5e31c5c52'),
    'pichu': ('Pikachu-colored Pichu', 'Spiky-eared Pichu at Ilex Forest', 21, 1, 'hgss',
        '00d8b703718f5c3f00f47babd6f4a057857c5e595fa691f3882323de3ec3da82'),
}

# English distribution Pokémon from Project Pokémon EventsGallery.
# Source snapshot f1f3095183ee54dca63216164adb1f278714ec55.
# Wonder Cards are still supplied by the user. Shared IDs are alternate
# distributions, so the game's received-card flag applies across variants.
DISTRIBUTION_GIFTS = {
    'tru-manaphy': ('TRU Manaphy', 1, 'dp',
        'cdc3f4a463b285b12a7eee9ee2f035dbb0d8626592cf005fb38185db2b801472'),
    'nws-manaphy': ('NWS Manaphy', 4, 'dp',
        '90fb480cd0d09ba4ce811c8850b7678fee26d77fb0933eb167244b126c8ae7e2'),
    'jbhf-manaphy': ('JBHF Manaphy', 5, 'dp',
        '753f61227b14878fba35b9a821e3a2641d5c197f3cbbc9dd10269dd873ec66be'),
    'e4all-manaphy': ('E4ALL Manaphy', 6, 'dp',
        'c06e7c1de59e39f9bbb2f364f6b9a29a751455fd411fdefbf150e7365e8f07a4'),
    'movie-darkrai-na': ('Movie Darkrai (NA)', 7, 'dp',
        '363dc87a0356c01ac08b5da471fb08152251a93ae14dd814daef6b6987690f3a'),
    'gamestop-deoxys': ('GameStop Deoxys', 8, 'dp',
        '4bab76810e4fcb95842a8933b3866a94517e9aa0baaa72557db7e25b5bb1a63a'),
    'movie-darkrai-uk': ('Movie Darkrai (UK)', 9, 'dp',
        '64b33272c72f4f94c380ec695e0e12fb6266aa6979f405cd1b357d0fb86ef152'),
    'movie-darkrai': ('Movie Darkrai', 10, 'dp',
        '5d272d268549b130df9abb7af8c14df64a75d848ba6f1223b5f105c0bddd2575'),
    'movie-darkrai-au': ('Movie Darkrai (AU)', 11, 'dp',
        'b8321f2616bf2632b44a8b26f3d28effe8c354935ef4d71a4af37215ba84012e'),
    'tru-dragonite': ('TRU Dragonite', 12, 'dp',
        'b664b63ec87db6d7cf4270e1b72084c9ca2bc439ce533c88872810f7057afb70'),
    'nzone-pikachu': ('Nzone Pikachu', 13, 'dp',
        '128bea5fb8086bea6128ac111dedf8acffe47f4ce1d6f1c90e834a98792c62e8'),
    'movie-shaymin-na': ('Movie Shaymin (NA)', 14, 'dp',
        'e072e6161fbd2b3ad3bb7c5e316aee9243f51e8d3df121ad77f1cd5b381131f8'),
    'movie-regigigas-na': ('Movie Regigigas (NA)', 15, 'dp',
        'b8aa38ff07952579aa6ce5b844aed528c74f9e52cb08a11962307b6d7e4389c0'),
    'movie-shaymin-uk': ('Movie Shaymin (UK)', 16, 'dp',
        'f7f4636e93f020223239971d2248eeb4f4664fcf11c2401ab58b35e78fffdb62'),
    'almia-darkrai': ('Almia Darkrai', 22, 'dp platinum hgss',
        '8e2017582a58c9e48af7341317ed445ffbc42680a156bc3a9fe41a2ea121d503'),
    'kyle-riolu': ('Kyle Riolu', 23, 'dp platinum hgss',
        '474a9001ad9f679321180fc7fecabcabb94908984eddcd11a247c32ff5568d92'),
    'gamestop-jirachi': ('Gamestop Jirachi', 24, 'dp platinum',
        '2e8737e6da8749d7e2eac2355ea51b755c69c038a1db8b200a9fa1f86efec841'),
    'night-sky-jirachi-gameplanet': ('Night Sky Jirachi (GamePlanet)', 24, 'dp platinum',
        'a189df8defdb3480d5ac5993db08ab2e278d3be029f6ba33837a062a6ffb7465'),
    'night-sky-jirachi': ('Night Sky Jirachi', 24, 'dp platinum hgss',
        '6e9d75c63d18270752b446fefecf20398ffbb182e4d655d98681d7d0466d0742'),
    'night-sky-jirachi-au': ('Night Sky Jirachi (AU)', 24, 'dp platinum hgss',
        '1facee1cafa4eda566611b2f72631bb12fbf70076702111d49dce696c7728f85'),
    'vgc-2010-eevee': ('VGC 2010 Eevee', 52, 'hgss',
        '3c480a0746ee44cef645a134893a49d555fc9f07b006d6725ccab2c73d1c8bc4'),
    'anniversary-mew': ('Anniversary Mew', 53, 'hgss',
        'fbd30cdca624366ae418d6c2bccff5ca14a666bc9b7acdcf00a95e23a609de8a'),
    'gamestop-raikou': ('GameStop Raikou', 59, 'dp platinum hgss',
        '7ac7e0c4e40aa93c2b042741c07d921abe322995d0a7c8c6d599ed2f0e39225c'),
    'winter-raikou': ('Winter Raikou', 59, 'dp platinum hgss',
        '49be75daaab915d0b0f8786e807f0e087a55af0b319e19decd52cf8852c86512'),
    'gamestop-entei': ('GameStop Entei', 60, 'dp platinum hgss',
        'e09cb7f0e7d98844bfa6b46948ca912abd72420eda45f8eefe318ecb3fca79dd'),
    'winter-entei': ('Winter Entei', 60, 'dp platinum hgss',
        'ce5cf3665f95b0b3ea2817e54be38d604f4f2b580aae8bcf00d3dd301ab28c3d'),
    'gamestop-suicune': ('GameStop Suicune', 61, 'dp platinum hgss',
        'f37400f8f6e56ccce9ffc28d58b2211d77c9ab25bb7833efb908d0ad48f088ad'),
    'winter-suicune': ('Winter Suicune', 61, 'dp platinum hgss',
        '1cc6091fed0e55f8df1f6ce511fad8aa9f911a26615d06a2f415f0bcb8d46fb1'),
    'ash-s-pikachu': ("Ash's Pikachu", 65, 'dp platinum hgss',
        'aa94c726917e1c42304a4214c63a6726a16ea58bd0c9c3657e08c0cfdaf3ae63'),
    'worlds-2010-crobat': ('Worlds 2010 Crobat', 68, 'dp platinum hgss',
        '13bd22b7db8a5f1af830e67be34de68438e38525dd03313055f5b5404026ef74'),
    'poketopia-pikachu': ('Poketopia Pikachu', 150, 'dp platinum hgss',
        '619824838da91dcc6d2e89d3de6df31be690308af2d13bf099e2c37d904da456'),
    'poketopia-electivire': ('Poketopia Electivire', 151, 'dp platinum hgss',
        'dcf1f359ff37242060de4f1cce530d51e833483ed355c3a8d547f58ce17addb6'),
    'poketopia-magmortar': ('Poketopia Magmortar', 152, 'dp platinum hgss',
        '0860b48748c63a1ee136a188c2dbe76f7ae8d17777eeff975e08ec396dbf9e31'),
    'worlds-2008-lucario': ('Worlds 2008 Lucario', 153, 'dp',
        'da37a44d54f3b925469ca58b1de48ae57e1cac45a37857b98e6ab01c3223d9bd'),
    'vgc-2009-milotic': ('VGC 2009 Milotic', 154, 'platinum',
        'e2f7b4b5d4c8f2f27ef2e732dfe1d336209b66287dc0da052fc1d8e6a63b1b70'),
    'vgc-2009-milotic-uk': ('VGC 2009 Milotic (UK)', 179, 'platinum',
        '27fddf1967839642cc51c3631ec25b547c5f9f356280ef567b581fc18b355a26'),
    'movie-regigigas-uk': ('Movie Regigigas (UK)', 180, 'dp platinum',
        '8480defc8cb80d4d3e18c299505282a7bcec9e2027ee04cd6abb8ba4ba1dd7ca'),
    'worlds-2009-weavile': ('Worlds 2009 Weavile', 181, 'dp platinum',
        'd286f49f86c19125381a00022766569103c498d865781d0019557df23defe8e3'),
    'oblivia-deoxys-attack': ('Oblivia Deoxys (Attack)', 182, 'dp platinum hgss',
        'a9a12e9065055564070593897dcda038b8c1c28e72823e94c91807e5014eb130'),
    'oblivia-deoxys-defense': ('Oblivia Deoxys (Defense)', 182, 'dp platinum hgss',
        '7b0d33bd4205a3eed0137f78febc77f4135f95ebeae12339f2f2eb13f32bf54b'),
    'oblivia-deoxys-normal': ('Oblivia Deoxys (Normal)', 182, 'dp platinum hgss',
        'b73e7e6a425faa0ade9d9a90d793df506a5c818c3e16e892275e3c25508d94ff'),
    'oblivia-deoxys-speed': ('Oblivia Deoxys (Speed)', 182, 'dp platinum hgss',
        '50db9cd6814fa44089e3f3171a8dd5e2dbc8b6953dbd9731603e0c8e216a5f67'),
    'oblivia-heatran': ('Oblivia Heatran', 183, 'dp platinum hgss',
        'e5cf771d960f4d52e9d297b231c1991a953a79c1205d3f8140b1dc9e764f92f5'),
    'oblivia-shaymin': ('Oblivia Shaymin', 184, 'dp platinum hgss',
        '110d1def9fdf5c3508c24cae4d5cf4b2cba3046855f693f2e75facffc254895e'),
}


def available_gifts(family):
    return [(key, title) for key, (title, _, families, _) in DISTRIBUTION_GIFTS.items()
            if family in families.split()]


def event_details(event, family=None):
    if event in EVENTS:
        return EVENTS[event]
    title, card_id, families, digest = DISTRIBUTION_GIFTS[event]
    if family not in families.split():
        raise ValueError(f"Choose a compatible game for {title}.")
    return title, "Distribution Pokémon", card_id, 1, family, digest


# ROM game codes, general size, storage offset and size, CRC footer size,
# Mystery Gift offset, and trainer language offset.
FORMATS = {
    "dp": ((b"ADAE", b"APAE"), 0xC100, 0xC100, 0x121E0, 20, 0xA6D0, 0x7D),
    "platinum": ((b"CPUE",), GENERAL_SIZE, GENERAL_SIZE, STORAGE_SIZE, 20, MYSTERY, 0x81),
    "hgss": ((b"IPKE", b"IPGE"), 0xF628, 0xF700, 0x12310, 16, 0x9D3C, 0x7D),
}


def active_block(save, start, size, block_id, crc_footer=20):
    candidates = []
    for partition in (0, PARTITION_SIZE):
        offset = partition + start
        block = save[offset:offset + size]
        major, minor, length, magic, index, crc = FOOTER.unpack_from(block, size - FOOTER.size)
        if (length, magic, index) == (size, MAGIC, block_id) and crc_hqx(block[:-crc_footer], 0xFFFF) == crc:
            candidates.append(((major, minor), offset))
    if not candidates:
        raise ValueError("No valid Gen 4 save block of the expected type.")
    if len(candidates) == 2 and candidates[0][0] == candidates[1][0]:
        raise ValueError("Both Gen 4 save partitions have the same revision.")
    return max(candidates)[1]


def find_platinum_saves(roots=None):
    return find_event_saves("platinum", roots)


def find_event_saves(family, roots=None):
    game_codes, general, storage, storage_size, footer, _, language = FORMATS[family]
    if roots is None:
        roots = (Path("/storage/roms/nds"), Path("/storage/games-external/roms/nds"))
    results = {}
    for root in roots:
        for rom in sorted(root.rglob("*")):
            if rom.suffix.lower() != ".nds" or not rom.is_file():
                continue
            try:
                with rom.open("rb") as handle:
                    handle.seek(12)
                    if handle.read(4) not in game_codes:
                        continue
                for directory in dict.fromkeys((rom.parent, root)):
                    for suffix in (".dsv", ".sav", ".srm"):
                        path = directory / (rom.stem + suffix)
                        if not path.is_file() or path.stat().st_size not in (SAVE_SIZE, SAVE_SIZE + DSV_FOOTER_SIZE):
                            continue
                        save = path.read_bytes()
                        start = active_block(save, 0, general, 0, footer)
                        active_block(save, storage, storage_size, 1, footer)
                        if save[start + language] == 2:
                            results.setdefault(path.resolve(), path)
            except (OSError, ValueError):
                continue
    return list(results.values())


def encrypt_pokemon_card(card):
    """Convert a pinned, decrypted PK4 gift into the DS on-save representation."""
    result = bytearray(card)
    pokemon = memoryview(result)[8:244]
    pid = struct.unpack_from("<I", pokemon)[0]
    checksum = struct.unpack_from("<H", pokemon, 6)[0]
    blocks = bytes(pokemon[8:136])
    if sum(word for word, in struct.iter_unpack("<H", blocks)) & 0xFFFF != checksum:
        raise ValueError("The archived Pokémon gift failed its PK4 checksum.")
    order = tuple(permutations(range(4)))[((pid >> 13) & 31) % 24]
    pokemon[8:136] = b"".join(blocks[32*i:32*(i+1)] for i in order)
    for start, end, seed in ((8, 136, checksum), (136, len(pokemon), pid)):
        for offset in range(start, end, 2):
            seed = (seed * 0x41C64E6D + 0x6073) & 0xFFFFFFFF
            word = struct.unpack_from("<H", pokemon, offset)[0]
            struct.pack_into("<H", pokemon, offset, word ^ (seed >> 16))
    return bytes(result)


def prepare_event(save, card, event, family=None):
    title, _, card_id, gift_type, family, card_hash = event_details(event, family)
    _, general, storage, storage_size, footer, mystery_offset, language = FORMATS[family]
    if len(save) != SAVE_SIZE and (
        len(save) != SAVE_SIZE + DSV_FOOTER_SIZE or not save.endswith(DSV_MAGIC)
        or struct.unpack_from("<II", save, SAVE_SIZE + 82) != (SAVE_SIZE, SAVE_SIZE)
    ):
        raise ValueError("Expected a 512 KiB Gen 4 battery save or its DraStic wrapper.")
    if (len(card) != CARD_SIZE or hashlib.sha256(card).hexdigest() != card_hash
        or struct.unpack_from("<H", card)[0] != gift_type
        or struct.unpack_from("<H", card, 0x150)[0] != card_id
    ):
        raise ValueError(f"Expected the archived English {title} Wonder Card.")
    if gift_type == 1:
        card = encrypt_pokemon_card(card)
    start = active_block(save, 0, general, 0, footer)
    active_block(save, storage, storage_size, 1, footer)
    if save[start + language] != 2:
        raise ValueError("This event requires a matching English Gen 4 save.")
    mystery = start + mystery_offset
    # Diamond and Pearl have eleven occupancy sentinels before the PGT array.
    sentinel_base = mystery + 0x100
    dp_sentinels = 11 * 4 if family == "dp" else 0
    gifts = [sentinel_base + dp_sentinels + i * GIFT_SIZE for i in range(8)]
    cards = [gifts[-1] + GIFT_SIZE + i * CARD_SIZE for i in range(3)]
    received = mystery + card_id // 8
    received_mask = 1 << (card_id % 8)
    if (save[received] & received_mask
        or any(save[offset:offset + 2] != b"\0\0"
               and struct.unpack_from("<H", save, offset + 0x150)[0] == card_id for offset in cards)
        or any(save[offset:offset + 2] == card[:2]
               and save[offset + 4:offset + GIFT_SIZE] == card[4:GIFT_SIZE] for offset in gifts)
    ):
        raise ValueError(f"{title} is already queued or recorded in this save.")
    gift_slot = next((offset for offset in gifts if save[offset:offset + 2] == b"\0\0"), None)
    card_slot = next((i for i, offset in enumerate(cards) if save[offset:offset + 2] == b"\0\0"), None)
    if gift_slot is None or card_slot is None:
        raise ValueError("Mystery Gift has no free gift or Wonder Card slot.")

    out = bytearray(save)
    out[cards[card_slot]:cards[card_slot] + CARD_SIZE] = card
    out[gift_slot:gift_slot + GIFT_SIZE] = card[:GIFT_SIZE]
    if family == "dp":
        # Diamond and Pearl use a one-based Wonder Card reference.
        out[gift_slot + 2] = card_slot + 1
        struct.pack_into("<I", out, sentinel_base + 4 * gifts.index(gift_slot), 0xEDB88320)
        struct.pack_into("<I", out, sentinel_base + 4 * (len(gifts) + card_slot), 0xEDB88320)
    else:
        out[gift_slot + 2] = (out[gift_slot + 2] & ~3) | card_slot
    out[received] |= received_mask
    out[mystery + 0xFF] |= 0x80
    out[start + 72] |= 1
    checksum = crc_hqx(out[start:start + general - footer], 0xFFFF)
    struct.pack_into("<H", out, start + general - 2, checksum)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path, required=True)
    parser.add_argument("--card", type=Path, required=True)
    parser.add_argument("--event", choices=(*EVENTS, *DISTRIBUTION_GIFTS), default="member-card")
    parser.add_argument("--family", choices=FORMATS, help="Target game for distribution gifts.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = prepare_event(args.save.read_bytes(), args.card.read_bytes(), args.event, args.family)
        with args.output.open("xb") as output:
            output.write(result)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(args.output)


if __name__ == "__main__":
    main()
