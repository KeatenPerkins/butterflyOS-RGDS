# SPDX-License-Identifier: GPL-2.0-or-later
"""Read DS Pokémon without modifying the battery save."""

from binascii import crc_hqx
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
SAVE_SIZE = 0x80000
RECORD_SIZE = 136
ROOTS = (Path('/storage/roms/nds'), Path('/storage/games-external/roms/nds'))
GAMES = {
    b'ADAE': (4, 'diamond', 'dp'), b'APAE': (4, 'pearl', 'dp'),
    b'CPUE': (4, 'platinum', 'platinum'), b'IPKE': (4, 'heartgold', 'hgss'),
    b'IPGE': (4, 'soulsilver', 'hgss'), b'IRBO': (5, 'black', 21),
    b'IRAO': (5, 'white', 20), b'IREO': (5, 'black 2', 23),
    b'IRDO': (5, 'white 2', 22),
}
# PKHeX BlockPosition, indexed by the PID shuffle value modulo 24.
ORDERS = ('0123', '0132', '0213', '0312', '0231', '0321', '1023', '1032',
          '2013', '3012', '2031', '3021', '1203', '1302', '2103', '3102',
          '2301', '3201', '1230', '1320', '2130', '3120', '2310', '3210')
NATURES = ('Hardy Lonely Brave Adamant Naughty Bold Docile Relaxed Impish Lax '
           'Timid Hasty Serious Jolly Naive Modest Mild Quiet Bashful Rash '
           'Calm Gentle Sassy Careful Quirky').split()


@lru_cache(maxsize=1)
def data():
    return json.loads((HERE / 'butterflyos-bdex-nds-data.json').read_text())


@lru_cache(maxsize=2)
def catalog(generation):
    source = data()
    personal = source[str(generation)]
    types = 'Normal Fighting Flying Poison Ground Rock Bug Ghost Steel Fire Water Grass Electric Psychic Ice Dragon Dark'.split()
    if generation == 4:
        types.insert(9, 'Unknown')
    return {
        'names': {i: source['names'][i] for i in range(1, len(personal))},
        'types': {str(i): sorted(set(row[6:8])) for i, row in enumerate(personal) if i},
        'type_names': {str(i): name for i, name in enumerate(types)},
        'base_stats': {str(i): row[:6] for i, row in enumerate(personal) if i},
        'moves': {str(i): name for i, name in enumerate(source['moves'])},
        'items': {str(i): name for i, name in enumerate(source['items'])},
    }


def battery(data):
    if len(data) == SAVE_SIZE:
        return data
    if (len(data) == SAVE_SIZE + 122 and data.endswith(b'|-DESMUME SAVE-|')
            and struct.unpack_from('<II', data, SAVE_SIZE + 82) == (SAVE_SIZE, SAVE_SIZE)):
        return data[:SAVE_SIZE]
    raise ValueError('Expected a raw DS battery save or DraStic .dsv.')


def matches(generation, roots=ROOTS):
    found = {}
    for root in roots:
        for rom in sorted(root.rglob('*')):
            if rom.suffix.lower() != '.nds' or not rom.is_file():
                continue
            try:
                with rom.open('rb') as stream:
                    stream.seek(12)
                    profile = GAMES.get(stream.read(4))
                if not profile or profile[0] != generation:
                    continue
                for directory in dict.fromkeys((rom.parent, root)):
                    for suffix in ('.dsv', '.sav', '.srm'):
                        path = directory / (rom.stem + suffix)
                        if path.is_file() and path.stat().st_size in (SAVE_SIZE, SAVE_SIZE + 122):
                            resolved = path.resolve()
                            if resolved in found and found[resolved][1] != profile:
                                found[resolved] = (path, None)
                            else:
                                found.setdefault(resolved, (path, profile))
            except OSError:
                continue
    return [entry for entry in found.values() if entry[1] is not None]


def decode_name(raw, generation):
    words = [n for (n,) in struct.iter_unpack('<H', raw)]
    text = []
    for word in words:
        if word in (0, 0xFFFF):
            break
        if generation == 4:
            text.append(data()['pk4_chars'].get(str(word), '�'))
        else:
            text.append({0x246D: '♂', 0x246E: '♀'}.get(word, chr(word)))
    return ''.join(text).encode('utf-8', 'replace').decode()


def decode_record(raw):
    if not any(raw) or raw == b'\xff' * RECORD_SIZE:
        return None
    pid, sanity, checksum = struct.unpack_from('<IHH', raw)
    if sanity:
        raise ValueError('A DS Pokémon record has an invalid status flag.')
    seed = checksum
    decoded = bytearray(raw)
    for offset in range(8, RECORD_SIZE, 2):
        seed = (seed * 0x41C64E6D + 0x6073) & 0xFFFFFFFF
        word = struct.unpack_from('<H', decoded, offset)[0]
        struct.pack_into('<H', decoded, offset, word ^ (seed >> 16))
    blocks = [decoded[i:i + 32] for i in range(8, RECORD_SIZE, 32)]
    decoded[8:] = b''.join(blocks[int(i)] for i in ORDERS[((pid >> 13) & 31) % 24])
    if sum(i for (i,) in struct.iter_unpack('<H', decoded[8:])) & 0xFFFF != checksum:
        raise ValueError('A DS Pokémon record failed its checksum.')
    return decoded


def experience_at(level, rate):
    cube = level ** 3
    if rate == 1:
        if level <= 50:
            return cube * (100 - level) // 50
        if level <= 68:
            return cube * (150 - level) // 100
        if level <= 98:
            return cube * ((1911 - 10 * level) // 3) // 500
        return cube * (160 - level) // 100
    if rate == 2:
        if level <= 15:
            return cube * ((level + 1) // 3 + 24) // 50
        if level <= 36:
            return cube * (level + 14) // 50
        return cube * (level // 2 + 32) // 50
    return (cube if rate == 0 else
            (6 * cube) // 5 - 15 * level ** 2 + 100 * level - 140 if rate == 3 else
            4 * cube // 5 if rate == 4 else 5 * cube // 4)


def gen5_box_block(table, box):
    start = 0x400 + box * 0x1000
    return start, 0xFF0, start + 0xFF2, table + (box + 1) * 2


def check_gen5_block(save, block):
    start, length, *checksums = block
    expected = crc_hqx(save[start:start + length], 0xFFFF)
    if any(struct.unpack_from('<H', save, offset)[0] != expected for offset in checksums):
        raise ValueError('A Gen 5 party or PC box failed its checksum.')


def records(save, profile, gen4, gen5, *, skip_bad_eggs=False):
    generation, game, family = profile
    save = battery(save)
    if generation == 4:
        _, general, storage, size, footer, _, language = gen4.FORMATS[family]
        start = gen4.active_block(save, 0, general, 0, footer)
        boxes = gen4.active_block(save, storage, size, 1, footer)
        if save[start + language] != 2:
            raise ValueError('Choose a matching English DS save.')
        trainer_at = start + language - 0x19
        trainer = decode_name(save[trainer_at:trainer_at + 16], generation)
        trainer_id = struct.unpack_from('<H', save, trainer_at + 16)[0]
        party = start + (0xA0 if family == 'platinum' else 0x98)
        party_width, box_count = 236, 18
        box_stride, box_header = (0x1000, 0) if family == 'hgss' else (0xFF0, 4)
    else:
        if gen5.save_version(save) != family:
            raise ValueError('The selected ROM and save versions do not match.')
        trainer = decode_name(save[0x19404:0x19414], generation)
        trainer_id = struct.unpack_from('<H', save, 0x19414)[0]
        party, party_width = 0x18E08, 220
        boxes, box_count, box_stride, box_header = 0x400, 24, 0x1000, 0
        table = (gen5.BW_BLOCKS if family < 22 else gen5.B2W2_BLOCKS)[2][0]
        checks = [(party - 8, 0x534, 0x19336, table + 0x34)]
        checks.extend(gen5_box_block(table, index) for index in range(box_count))
        for block in checks:
            check_gen5_block(save, block)
    count = save[party - 4]
    if count > 6:
        raise ValueError('The DS save has an invalid party count.')
    slots = [('party', -1, i, party + i * party_width) for i in range(count)]
    slots.extend(('box', box, slot, boxes + box_header + box * box_stride + slot * RECORD_SIZE)
                 for box in range(box_count) for slot in range(30))
    source = data()
    personal = source[str(generation)]
    result = []
    for kind, box, slot, offset in slots:
        raw = save[offset:offset + RECORD_SIZE]
        if skip_bad_eggs and struct.unpack_from('<H', raw, 4)[0] == 4:
            continue
        decoded = decode_record(raw)
        if decoded is None:
            continue
        pid = struct.unpack_from('<I', decoded)[0]
        species, item, ot_id, secret, exp = struct.unpack_from('<HHHHI', decoded, 8)
        if species == 0:
            continue
        if not 1 <= species < len(personal):
            raise ValueError('A DS Pokémon has a species outside the selected generation.')
        ivs = struct.unpack_from('<I', decoded, 0x38)[0]
        level = next((n for n in range(100, 1, -1) if exp >= experience_at(n, personal[species][8])), 1)
        nature = pid % 25 if generation == 4 else decoded[0x41]
        gender = (decoded[0x40] >> 1) & 3
        result.append(dict(kind=kind, box=box, slot=slot, key=f'{kind}:{box}:{slot}',
            fingerprint=hashlib.sha256(raw).hexdigest(), raw=raw.hex(), dex=species,
            species=species, name=decode_name(decoded[0x48:0x5E], generation) or source['names'][species],
            ot=decode_name(decoded[0x68:0x78], generation), ot_id=ot_id, secret_id=secret,
            experience=exp, level=level, held_item=item, friendship=decoded[0x14],
            ability=decoded[0x15], evs=list(decoded[0x18:0x1E]), ivs=[(ivs >> (5*i)) & 31 for i in range(6)],
            moves=list(struct.unpack_from('<4H', decoded, 0x28)), pp=list(decoded[0x30:0x34]),
            pp_ups=list(decoded[0x34:0x38]), egg=bool(ivs & (1 << 30)),
            shiny=(ot_id ^ secret ^ (pid >> 16) ^ (pid & 0xFFFF)) < 8,
            gender=('Male', 'Female', 'Genderless', 'Unknown')[gender],
            nature_index=nature, nature=NATURES[nature] if nature < 25 else 'Unknown', form=decoded[0x40] >> 3,
            personality=pid, origin_game=decoded[0x5F], pokerus=decoded[0x82],
            met_level=decoded[0x84] & 127, ball=decoded[0x83]))
    return trainer, str(trainer_id), game, result


def gen4_empty_slots(save, profile, gen4):
    _, _, family = profile
    _, general, storage, size, footer, _, language = gen4.FORMATS[family]
    start = gen4.active_block(save, 0, general, 0, footer)
    if save[start + language] != 2:
        raise ValueError('Choose a matching English Gen 4 save.')
    active = gen4.active_block(save, storage, size, 1, footer)
    header, stride = (0, 0x1000) if family == 'hgss' else (4, 0xFF0)
    slots = {}
    for box in range(18):
        empty = empty_box_slots(save, active + header + box * stride)
        if empty:
            slots[box] = empty
    return active, slots


def prepare_gen4_copy(original, profile, gen4, record, box, slot):
    raw = battery(original)
    active, slots = gen4_empty_slots(raw, profile, gen4)
    target = slots.get(box, {}).get(slot)
    if target is None:
        raise ValueError('This PC slot is occupied. Select an empty slot.')
    updated = bytearray(original)
    pokemon = bytes.fromhex(record['raw'])
    if (len(pokemon) != RECORD_SIZE or hashlib.sha256(pokemon).hexdigest() != record['fingerprint']
            or decode_record(pokemon) is None):
        raise ValueError('Stored Pokémon failed its record check.')
    updated[target:target + RECORD_SIZE] = pokemon
    _, _, storage, size, footer, _, _ = gen4.FORMATS[profile[2]]
    struct.pack_into('<H', updated, active + size - 2,
                     crc_hqx(updated[active:active + size - footer], 0xFFFF))
    if gen4.active_block(updated, storage, size, 1, footer) != active:
        raise ValueError('The prepared Gen 4 save failed verification.')
    if updated[target:target + RECORD_SIZE] != pokemon:
        raise ValueError('The prepared Pokémon did not match the stored record.')
    return updated



def export_family(profile):
    generation, _, family = profile
    if generation == 4:
        return generation, family
    return generation, family < 22


def empty_box_slots(save, start):
    slots = {}
    for slot in range(30):
        offset = start + slot * RECORD_SIZE
        decoded = decode_record(save[offset:offset + RECORD_SIZE])
        if decoded is None or struct.unpack_from('<H', decoded, 8)[0] == 0:
            slots[slot] = offset
    return slots


def gen5_empty_slots(save, profile, gen5):
    _, _, version = profile
    if gen5.save_version(save) != version:
        raise ValueError('The selected ROM and save versions do not match.')
    table = (gen5.BW_BLOCKS if version < 22 else gen5.B2W2_BLOCKS)[2][0]
    boxes = {}
    for box in range(24):
        block = gen5_box_block(table, box)
        check_gen5_block(save, block)
        slots = empty_box_slots(save, block[0])
        if slots:
            boxes[box] = slots
    return boxes


def prepare_gen5_copy(original, profile, gen5, record, box, slot):
    raw = battery(original)
    target = gen5_empty_slots(raw, profile, gen5).get(box, {}).get(slot)
    if target is None:
        raise ValueError('This PC slot is occupied. Select an empty slot.')
    pokemon = bytes.fromhex(record['raw'])
    if (len(pokemon) != RECORD_SIZE or hashlib.sha256(pokemon).hexdigest() != record['fingerprint']
            or decode_record(pokemon) is None):
        raise ValueError('Stored Pokémon failed its record check.')
    updated = bytearray(original)
    updated[target:target + RECORD_SIZE] = pokemon
    table = (gen5.BW_BLOCKS if profile[2] < 22 else gen5.B2W2_BLOCKS)[2]
    block = gen5_box_block(table[0], box)
    for block_info in (block, table):
        checksum = gen5.block_crc(updated, block_info)
        for offset in set(block_info[2:]):
            struct.pack_into('<H', updated, offset, checksum)
    gen5.save_version(updated)
    check_gen5_block(updated, block)
    if updated[target:target + RECORD_SIZE] != pokemon:
        raise ValueError('The prepared Pokémon did not match the stored record.')
    return updated


# (source species, required held item) -> evolved species. Zero means no item required.
TRADE_EVOLUTIONS = {
    (64, 0): 65, (67, 0): 68, (75, 0): 76, (93, 0): 94,
    (61, 221): 186, (79, 221): 199, (95, 233): 208, (123, 233): 212,
    (117, 235): 230, (137, 252): 233, (366, 226): 367, (366, 227): 368,
    (112, 321): 464, (125, 322): 466, (126, 323): 467,
    (233, 324): 474, (356, 325): 477,
}
GEN5_TRADE_EVOLUTIONS = {(525, 0): 526, (533, 0): 534, (349, 537): 350}
PARTNER_EVOLUTIONS = {588: (616, 589), 616: (588, 617)}
EVERSTONE = 229


def evolution_candidate(record, partner, generation):
    if record['egg']:
        return None
    species, item = record['species'], record['held_item']
    if generation == 5 and species in PARTNER_EVOLUTIONS:
        required, evolved = PARTNER_EVOLUTIONS[species]
        if not partner['egg'] and partner['species'] == required and EVERSTONE not in (item, partner['held_item']):
            return evolved, False
    target = TRADE_EVOLUTIONS.get((species, item))
    if generation == 5:
        target = GEN5_TRADE_EVOLUTIONS.get((species, item), target)
    if target is not None and item:
        return target, True
    if item == EVERSTONE and species != 64:
        return None
    target = TRADE_EVOLUTIONS.get((species, 0))
    if generation == 5:
        target = GEN5_TRADE_EVOLUTIONS.get((species, 0), target)
    return (target, False) if target is not None else None


def encode_record(decoded):
    result = bytearray(decoded)
    checksum = sum(value for (value,) in struct.iter_unpack('<H', decoded[8:])) & 0xFFFF
    struct.pack_into('<H', result, 6, checksum)
    pid = struct.unpack_from('<I', decoded)[0]
    for index, source in enumerate(ORDERS[((pid >> 13) & 31) % 24]):
        start = 8 + int(source) * 32
        result[start:start + 32] = decoded[8 + index * 32:40 + index * 32]
    seed = checksum
    for offset in range(8, RECORD_SIZE, 2):
        seed = (seed * 0x41C64E6D + 0x6073) & 0xFFFFFFFF
        word = struct.unpack_from('<H', result, offset)[0]
        struct.pack_into('<H', result, offset, word ^ (seed >> 16))
    if decode_record(result) != result[:8] + decoded[8:]:
        raise ValueError('The evolved Pokémon failed readback verification.')
    return bytes(result)


def apply_trade_evolution(record, generation, candidate):
    raw = bytes.fromhex(record['raw'])
    if candidate is None:
        return raw
    species, consume = candidate
    decoded = decode_record(raw)
    if decoded is None:
        raise ValueError('The selected Pokémon record is empty.')
    nicknamed = bool(decoded[0x3B] & 0x80)
    if not nicknamed:
        if decoded[0x17] != 2:
            raise ValueError('A non-English default name requires keeping this Pokémon unevolved.')
        name = catalog(generation)['names'][species]
        if generation == 4:
            chars = {char: int(index) for index, char in data()['pk4_chars'].items()
                     if 0x121 <= int(index) <= 0x1DE}
            codes = [chars[char] for char in name.upper()]
        else:
            codes = [ord(char) for char in name]
        name_words = (codes + [0xFFFF] * 11)[:11]
        struct.pack_into('<11H', decoded, 0x48, *name_words)
    original = struct.unpack_from('<H', decoded, 8)[0]
    abilities = data()['abilities' + str(generation)]
    current, evolved = abilities[original], abilities[species]
    pid = struct.unpack_from('<I', decoded)[0]
    if generation == 5 and decoded[0x42] & 1:
        slot = 2
    elif current[0] != current[1] and decoded[0x15] == current[1]:
        slot = 1
    elif current[0] != current[1] and decoded[0x15] == current[0]:
        slot = 0
    else:
        slot = ((pid >> 16) if generation == 5 else pid) & 1
    decoded[0x15] = evolved[slot] or evolved[0]
    struct.pack_into('<H', decoded, 8, species)
    if consume:
        struct.pack_into('<H', decoded, 10, 0)
    return encode_record(decoded)


def replace_box_record(original, profile, gen4, gen5, record, replacement):
    """Replace one occupied PC slot and verify the destination checksum."""
    generation, _, family = profile
    raw = battery(original)
    box, slot = record['box'], record['slot']
    updated = bytearray(original)
    if generation == 4:
        _, _, storage, size, footer, _, _ = gen4.FORMATS[family]
        active = gen4.active_block(raw, storage, size, 1, footer)
        header, stride = (0, 0x1000) if family == 'hgss' else (4, 0xFF0)
        position = active + header + box * stride + slot * RECORD_SIZE
    else:
        table = (gen5.BW_BLOCKS if family < 22 else gen5.B2W2_BLOCKS)[2]
        block = gen5_box_block(table[0], box)
        position = block[0] + slot * RECORD_SIZE
    if raw[position:position + RECORD_SIZE].hex() != record['raw']:
        raise ValueError('The selected PC slot changed.')
    if len(replacement) != RECORD_SIZE or decode_record(replacement) is None:
        raise ValueError('The incoming Pokémon record failed verification.')
    updated[position:position + RECORD_SIZE] = replacement
    if generation == 4:
        struct.pack_into('<H', updated, active + size - 2,
                         crc_hqx(updated[active:active + size - footer], 0xFFFF))
        if gen4.active_block(updated, storage, size, 1, footer) != active:
            raise ValueError('The prepared save failed verification.')
    else:
        for section in (block, table):
            checksum = gen5.block_crc(updated, section)
            for offset in set(section[2:]):
                struct.pack_into('<H', updated, offset, checksum)
        gen5.save_version(updated)
        check_gen5_block(updated, block)
    return updated


def check_same_generation_destination(payload, profile, source_profile):
    if export_family(source_profile) == export_family(profile):
        return
    decoded = decode_record(payload)
    species, held_item = struct.unpack_from('<HH', decoded, 8)
    form = decoded[0x40] >> 3
    generation, game, family = profile
    if generation == 4 and family == 'dp' and held_item == 112:
        raise ValueError('The Griseous Orb cannot be held in Diamond or Pearl.')
    # These forms have no equivalent in the receiving games.
    if generation == 4 and form and (
            (family == 'dp' and species in (479, 487, 492))
            or (family != 'hgss' and species == 172)):
        raise ValueError(f'This Pokémon form is unavailable in {game.title()}.')
    if generation == 5 and form and (species == 646 or
            (family < 22 and species in (641, 642, 645, 647))):
        raise ValueError(f'This Pokémon form cannot be traded into {game.title()}.')


def convert_gen4_to_gen5(record):
    """Create the Gen 5 copy format while preserving equivalent held items."""
    if record['egg']:
        raise ValueError('Hatch this egg in Gen 4 before copying it to Gen 5.')
    decoded = decode_record(bytes.fromhex(record['raw']))
    if decoded is None:
        raise ValueError('The selected Pokémon record is empty.')
    species, old_item = struct.unpack_from('<HH', decoded, 8)
    if species == 172 and decoded[0x40] >> 3:
        raise ValueError('Spiky-eared Pichu has no Gen 5 equivalent.')
    new_item = old_item if old_item in data()['transfer_held_items'] else 0
    struct.pack_into('<H', decoded, 10, new_item)
    for offset, length in ((0x48, 22), (0x68, 16)):
        name = decode_name(decoded[offset:offset + length], 4)
        words = name.encode('utf-16-le')
        if len(words) >= length:
            raise ValueError('The converted Pokémon name exceeds Gen 5 storage.')
        decoded[offset:offset + length] = words + b'\xff\xff' + bytes(length - len(words) - 2)
    pid = struct.unpack_from('<I', decoded)[0]
    decoded[0x41] = pid % 25
    decoded[0x42:0x48] = bytes(6)
    decoded[0x83] = max(decoded[0x83], decoded[0x86])
    decoded[0x86:0x88] = bytes(2)
    decoded[0x84] = (decoded[0x84] & 0x80) | record['level']
    decoded[0x14] = 70
    if species == 292:
        decoded[0x40] = (decoded[0x40] & ~6) | 4
    transfer_location = 30001
    if decoded[0x40] & 1 and decoded[0x5F] in (7, 8, 10, 11, 12):
        if species in (243, 244, 245):
            transfer_location = 30012
        elif species == 251:
            transfer_location = 30010
    struct.pack_into('<H', decoded, 0x80, transfer_location)
    raw = encode_record(decoded)
    return dict(record, raw=raw.hex(), fingerprint=hashlib.sha256(raw).hexdigest(),
                held_item=new_item), old_item, new_item
