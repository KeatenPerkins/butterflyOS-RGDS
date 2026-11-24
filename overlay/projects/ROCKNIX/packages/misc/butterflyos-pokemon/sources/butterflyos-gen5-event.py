#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Queue archived English Gen 5 Mystery Gifts on Nintendo DS battery saves."""

from binascii import crc_hqx
import hashlib
from pathlib import Path
import struct

SAVE_SIZE = 0x80000
DSV_FOOTER_SIZE = 122
CARD_SIZE = 0xCC
# Project Pokémon EventsGallery, snapshot f1f3095183ee54dca63216164adb1f278714ec55.
# Filename, display title, Wonder Card ID, compatible save versions, SHA-256.
LIBERTY_PASS = ("liberty-pass.pgf", "Liberty Pass", 2046, (20, 21),
                "c62055f4759e92b5b7b8718f32b404dd0f806bc4e5544de2a3b27b7682e85d7b")
GIFTS = (
    ('0002 BW - SMR2011 Karrablast (ENG).pgf', 'SMR2011 Karrablast', 2, (20, 21),
     'b9aa0b3ff23e5a7ed35bf6512dc68282c982d7ef9b5707c7f12d870e6084e3db'),
    ('0003 BW - SMR2011 Shelmet (ENG).pgf', 'SMR2011 Shelmet', 3, (20, 21),
     '65c67057cbdb9cbb11afdbbf4abc10874621f001ac62869269052a8689ff159d'),
    ('0028 BW - 2011WIN Darkrai (ENG).pgf', '2011WIN Darkrai', 28, (20, 21),
     'f4e0c769081ad7ca118da16f1cbfc6644932014bf5c8c1bc0465e190920703cd'),
    ('0028 BW - 2012MAY Darkrai (ENG).pgf', '2012MAY Darkrai', 28, (20, 21),
     'b1bfcf26609f63f437bb4a2c864d66501efac6666199bffb1f63746506cd4ed7'),
    ('0029 BW - (Trainer) Axew Egg (ENG).pgf', '(Trainer) Axew Egg', 29, (20, 21),
     '305686deb4fea2c4e6fffa99f8df27bbca92ca032c8a1521c06ff30d934c4a7a'),
    ('0029 BW - (Trainer) Pansage Egg (ENG).pgf', '(Trainer) Pansage Egg', 29, (20, 21),
     '5316c23330ba0ddcca9e7743251d4e5e91e6f41bdba7261e5c198e46bf2402a4'),
    ('0029 BW - (Trainer) Pidove Egg (ENG).pgf', '(Trainer) Pidove Egg', 29, (20, 21),
     '6c20983a0184798a110b3da25ff2eb0bd2eea91953a4a472ee2507b9fd40521e'),
    ('0030 BW - Event11 Zoroark (ENG).pgf', 'Event11 Zoroark', 30, (20, 21),
     '2d151d3ebce0f7d54b9183a57d209c6c01033fb5a56e69a32b67d596c21f9da1'),
    ('0030 BW - SMR2011 Zoroark (ENG).pgf', 'SMR2011 Zoroark', 30, (20, 21),
     'e7d70f078b25d636e2849c5771e10ab79f3a791904a9ea550f1836dd94190e5c'),
    ('0032 BW - Movie14 Victini (ENG).pgf', 'Movie14 Victini', 32, (20, 21),
     'c36f8edbb4c585b479a9234fa0a51cdf6b3c853c0c3238f35efa98ffa9cdc868'),
    ('0033 B - SPR2012 Zekrom (ENG).pgf', 'SPR2012 Zekrom', 33, (21,),
     '713344395aee78c7131525a6a1888477133c262636d383a17b29599a5565d7a6'),
    ('0033 B [LW] - SPR2012 Zekrom (ENG).pgf', 'SPR2012 Zekrom [LW]', 33, (21,),
     'e549b7290c2317ebc7bdc1ab4e96573ae718af21655a49ba909abf47ed8e93e5'),
    ('0033 W - SPR2012 Reshiram (ENG).pgf', 'SPR2012 Reshiram', 33, (20,),
     'd609dcd3bea3b844a8a3dba55903422054d72feccfa60e21c96574bb5d7b195a'),
    ('0033 W [LW] - SPR2012 Reshiram (ENG).pgf', 'SPR2012 Reshiram [LW]', 33, (20,),
     '55319245eb4a701d5c46c5e3357aeeb23b3b1d12284c5c7b2937d56b7c9e741f'),
    ('0037 BW - WORLD11 Scrafty (ENG).pgf', 'WORLD11 Scrafty', 37, (20, 21),
     'cfd1fb7a6dcd6a20ade1c988e4099d05685387220ba5b4847c241699194e01dc'),
    ('0048 BW - FEB2012 Mewtwo (ENG).pgf', 'FEB2012 Mewtwo', 48, (20, 21),
     '7065bb2ca133a0fe247a0ab5fe35a16c6e12f55956fb2a50a6823e172cdd8e43'),
    ('0061 BW - VGC12 Larvitar (ENG).pgf', 'VGC12 Larvitar', 61, (20, 21),
     '106ac802a85478732087c18e16f638498f1f80267303ce70bb1b0eef88570a5a'),
    ('0069 BW - SMR2012 Keldeo (ENG).pgf', 'SMR2012 Keldeo', 69, (20, 21),
     '26f5906c8f5fef8e21c8723eb7ff3af112f79e4e7550ed9a30424bb90cabb3eb'),
    ('0071 BW - SMR2012 Pikachu (ENG).pgf', 'SMR2012 Pikachu', 71, (20, 21),
     '44580ade66718d3a131aa4c60c5201db4aabc4608ee56d78a24168eeb93c356c'),
    ('0096 BW - Fes Pikachu (ENG).pgf', 'Fes Pikachu', 96, (20, 21),
     '22f747df1acc48031b3df4218ced7d9d3da812d5ee743b471aab344c36ed5571'),
    ('0099 B2W2 - Plasma Genesect (ENG).pgf', 'Plasma Genesect', 99, (22, 23),
     '0e2d8cf6da8f0739a46ebcbf3eed985ff3b5485a8fbad78397430a630e75d6eb'),
    ('0100 BW - WORLD12 Pikachu (ENG).pgf', 'WORLD12 Pikachu', 100, (20, 21),
     '56ad66590e093aa2391bfec009ac379e4da4d07a43eded8472600caec3bf2531'),
    ('0128 B2W2 - WIN2013 Keldeo (ENG).pgf', 'WIN2013 Keldeo', 128, (22, 23),
     'd5cf1b2d80628c4483fe172f23d4cf27c70dabcde3ba8e03d782a5a997059737'),
    ('0129 BWB2W2 - SPR2013 Meloetta (ENG).pgf', 'SPR2013 Meloetta', 129, (20, 21, 22, 23),
     '690a03c07f48ed941da53bd845e52a260d5ac7534af9b17800dcb6973038abb8'),
    ('0130 BWB2W2 - Abram Cloyster (ENG).pgf', 'Abram Cloyster', 130, (20, 21, 22, 23),
     'b0044f0d17ced9a04be701e0b1b421c97032e0c30698ac81a70304a3be210bd8'),
    ('0131 BWB2W2 - Toler Ludicolo (ENG).pgf', 'Toler Ludicolo', 131, (20, 21, 22, 23),
     '0131d6bbb12d31e10323e26403ac547d65ba755f37ebe56c033d034dae478bd1'),
    ('0132 BWB2W2 - Ray Metagross (ENG).pgf', 'Ray Metagross', 132, (20, 21, 22, 23),
     '48e1007d0b3413bd8a6759b33b478d2ccad2170bada2099dde48fbb595e432b8'),
    ('0133 B2W2 - Plasma Deoxys (ENG).pgf', 'Plasma Deoxys', 133, (22, 23),
     '304d5319aeb3227975c69a467c19cd17874901075bd262ad0625129e5dbc450e'),
    ('0135 BWB2W2 - Ｐヒルズ Mewtwo (ENG).pgf', 'Ｐヒルズ Mewtwo', 135, (20, 21, 22, 23),
     '222e68430921ae7b1d8c86b121509a55a97dd3d6f4f2888e92017e5975508a5f'),
    ('0148 BWB2W2 - (08193) SUM2013 Shiny Dialga (ENG).pgf', '(08193) SUM2013 Shiny Dialga', 148, (20, 21, 22, 23),
     '796cc6754352c9753fd3358d97f974d45b49f5dcaafa144c7bfccd27218e3445'),
    ('0148 BWB2W2 - (08303) SUM2013 Shiny Dialga (ENG).pgf', '(08303) SUM2013 Shiny Dialga', 148, (20, 21, 22, 23),
     'a7858c64c3a6ca7ff64afb6b2db4872a91b96e047c9ddc0cf46c48f5043adb78'),
    ('0149 BWB2W2 - (09093) SUM2013 Shiny Palkia (ENG).pgf', '(09093) SUM2013 Shiny Palkia', 149, (20, 21, 22, 23),
     'dd7a2a5f091b5181a8f8d5f70631d2a65b9a912a72bdda78288e235c19633477'),
    ('0149 BWB2W2 - (09133) SUM2013 Shiny Palkia (ENG).pgf', '(09133) SUM2013 Shiny Palkia', 149, (20, 21, 22, 23),
     '28fa4e9674bc56297da41908c9e1066090f21c5901567aed428a1e34c57c585a'),
    ('0150 BWB2W2 - (09273) SUM2013 Shiny Giratina (ENG).pgf', '(09273) SUM2013 Shiny Giratina', 150, (20, 21, 22, 23),
     '34010b0ae9c7fc4206106b7ff83b23dc3cae788f8edc5b3e32c0dd78767c5f3d'),
    ('0150 BWB2W2 - (09303) SUM2013 Shiny Giratina (ENG).pgf', '(09303) SUM2013 Shiny Giratina', 150, (20, 21, 22, 23),
     '2fdbe360f541b630afce7b5a34fc7dccaee0ad33c2b54c9b030626efe2a8e089'),
    ('0155 BWB2W2 - WORLD13 Smeargle (ENG).pgf', 'WORLD13 Smeargle', 155, (20, 21, 22, 23),
     '6d05dd9f3bb32ad55bf301211762112d30abcc9f7a3d8a3bc8ac009214825cb0'),
)
ROM_VERSIONS = {b"IRBO": 21, b"IRAO": 20, b"IREO": 23, b"IRDO": 22}
GAME_NAMES = {20: "White", 21: "Black", 22: "White 2", 23: "Black 2"}
BW_BLOCKS = (
    (0x19400, 0x68, 0x1946A, 0x23F36),  # Trainer
    (0x1C800, 0xA94, 0x1D296, 0x23F44),  # Mystery Gift
    (0x23F00, 0x8C, 0x23F9A, 0x23F9A),  # Checksum table
)
B2W2_BLOCKS = (
    (0x19400, 0xB0, 0x194B2, 0x25F36),
    (0x1C800, 0xA94, 0x1D296, 0x25F44),
    (0x25F00, 0x94, 0x25FA2, 0x25FA2),
)


def block_crc(save, block):
    start, length, _, _ = block
    return crc_hqx(save[start:start + length], 0xFFFF)


def save_version(save):
    if len(save) != SAVE_SIZE and (
        len(save) != SAVE_SIZE + DSV_FOOTER_SIZE
        or not save.endswith(b"|-DESMUME SAVE-|")
        or struct.unpack_from("<II", save, SAVE_SIZE + 82) != (SAVE_SIZE, SAVE_SIZE)
    ):
        raise ValueError("Expected a 512 KiB battery save or its DraStic wrapper.")
    language, version = save[0x1941E:0x19420]
    if language != 2 or version not in GAME_NAMES:
        raise ValueError("Mystery Gift requires an English Black, White, Black 2 or White 2 save.")
    blocks = BW_BLOCKS if version in (20, 21) else B2W2_BLOCKS
    for block in blocks:
        expected = block_crc(save, block)
        if any(struct.unpack_from("<H", save, offset)[0] != expected for offset in block[2:]):
            raise ValueError("The Gen 5 save block or checksum table is invalid.")
    return version


def find_saves(roots=None):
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
                    version = ROM_VERSIONS.get(handle.read(4))
            except OSError:
                continue
            if version is None:
                continue
            for directory in dict.fromkeys((rom.parent, root)):
                for suffix in (".dsv", ".sav", ".srm"):
                    path = directory / (rom.stem + suffix)
                    try:
                        if path.stat().st_size not in (SAVE_SIZE, SAVE_SIZE + DSV_FOOTER_SIZE):
                            continue
                        if save_version(path.read_bytes()) == version:
                            results.setdefault(path.resolve(), (path, version))
                    except (OSError, ValueError):
                        continue
    return list(results.values())


def crypt_album(album):
    seed = struct.unpack_from("<I", album, len(album) - 4)[0]
    for offset in range(0, len(album) - 4, 2):
        seed = (seed * 0x41C64E6D + 0x6073) & 0xFFFFFFFF
        word = struct.unpack_from("<H", album, offset)[0]
        struct.pack_into("<H", album, offset, word ^ (seed >> 16))


def prepare_event(save, card, gift=LIBERTY_PASS):
    version = save_version(save)
    _, title, card_id, compatible, digest = gift
    if version not in compatible:
        raise ValueError(f"{title} is unavailable for {GAME_NAMES[version]}.")
    if len(card) != CARD_SIZE or hashlib.sha256(card).hexdigest() != digest:
        raise ValueError(f"Expected the archived English {title} card.")

    _, album_block, checksum_table = BW_BLOCKS if version in (20, 21) else B2W2_BLOCKS
    start, length, _, _ = album_block
    album = bytearray(save[start:start + length])
    crypt_album(album)
    received, bit = divmod(card_id, 8)
    slots = [0x100 + index * CARD_SIZE for index in range(12)]
    if (album[received] & (1 << bit)
            or any(album[offset + 0xB3] and struct.unpack_from("<H", album, offset + 0xB0)[0] == card_id
                   for offset in slots)):
        raise ValueError(f"{title} is already queued or recorded in this save.")
    slot = next((offset for offset in slots if not any(album[offset:offset + CARD_SIZE])), None)
    if slot is None:
        raise ValueError("Mystery Gift has no free Wonder Card slot.")
    album[slot:slot + CARD_SIZE] = card
    album[received] |= 1 << bit
    crypt_album(album)

    updated = bytearray(save)
    updated[start:start + length] = album
    for block in (album_block, checksum_table):
        checksum = block_crc(updated, block)
        for offset in set(block[2:]):
            struct.pack_into("<H", updated, offset, checksum)
    return updated
