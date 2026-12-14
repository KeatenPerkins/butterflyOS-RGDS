# SPDX-License-Identifier: GPL-2.0-or-later
"""DS save backend for the local PokéDaisy EV editor."""

from binascii import crc_hqx
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import re
import struct
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def load(name):
    spec = spec_from_file_location(name, HERE / f'butterflyos-{name}.py')
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


nds, gen4, gen5 = (load(name) for name in ('bdex-nds', 'gen4-event', 'gen5-event'))


def stat_values(base, ivs, evs, level, nature, species):
    result = [(2 * b + i + e // 4) * level // 100 for b, i, e in zip(base, ivs, evs)]
    result[0] = 1 if species == 292 else result[0] + level + 10
    for i in range(1, 6):
        bias = (i == 1 + nature // 5) - (i == 1 + nature % 5)
        result[i] = (result[i] + 5) * (100 + 10 * bias) // 100
    return result


def crypt_party(tail, pid):
    result = bytearray(tail)
    for offset in range(0, len(result), 2):
        pid = (pid * 0x41C64E6D + 0x6073) & 0xFFFFFFFF
        word = struct.unpack_from('<H', result, offset)[0]
        struct.pack_into('<H', result, offset, word ^ (pid >> 16))
    return result


def prepare(original, profile, record, evs):
    if len(evs) != 6 or any(not 0 <= ev <= 255 for ev in evs) or sum(evs) > 510:
        raise ValueError('EVs must be 0–255 each and at most 510 total.')
    if record['egg']:
        raise ValueError('Eggs cannot be edited.')
    decoded = nds.decode_record(bytes.fromhex(record['raw']))
    decoded[0x18:0x1E] = bytes(evs)
    replacement = nds.encode_record(decoded)
    if record['kind'] == 'box':
        return nds.replace_box_record(original, profile, gen4, gen5, record, replacement)

    generation, _, family = profile
    raw = nds.battery(original)
    if generation == 4:
        _, length, _, _, footer, _, _ = gen4.FORMATS[family]
        active = gen4.active_block(raw, 0, length, 0, footer)
        party = active + (0xA0 if family == 'platinum' else 0x98)
        width = 236
    else:
        party, width = 0x18E08, 220
        table = (gen5.BW_BLOCKS if family < 22 else gen5.B2W2_BLOCKS)[2]
        block = (party - 8, 0x534, 0x19336, table[0] + 0x34)
    pos = party + record['slot'] * width
    core_end = pos + nds.RECORD_SIZE
    tail = crypt_party(raw[core_end:pos + width], record['personality'])
    level = tail[4]
    if not 1 <= level <= 100:
        raise ValueError('The party Pokémon has an invalid level.')
    old_hp, *old_stats = struct.unpack_from('<7H', tail, 6)
    base = nds.data()[str(generation)][record['species']][:6]
    existing = stat_values(base, record['ivs'], record['evs'], level, record['nature_index'], record['species'])
    stats = stat_values(base, record['ivs'], evs, level, record['nature_index'], record['species'])
    for index, old in enumerate(old_stats):
        if old == existing[index] and not record['form']:
            continue
        candidates = set()
        for value in range(1, 256):
            sample = list(base)
            sample[index] = value
            old_value = stat_values(sample, record['ivs'], record['evs'], level,
                                    record['nature_index'], record['species'])[index]
            if old_value == old:
                candidates.add(stat_values(sample, record['ivs'], evs, level,
                                           record['nature_index'], record['species'])[index])
        if len(candidates) != 1:
            raise ValueError('Could not verify this Pokémon’s party stats. Move it to a PC Box first.')
        stats[index] = candidates.pop()
    hp = max(1, min(stats[0], old_hp + stats[0] - old_stats[0])) if old_hp else 0
    struct.pack_into('<7H', tail, 6, hp, *stats)
    updated = bytearray(original)
    updated[pos:core_end] = replacement
    updated[core_end:pos + width] = crypt_party(tail, record['personality'])
    if generation == 4:
        struct.pack_into('<H', updated, active + length - 2,
                         crc_hqx(updated[active:active + length - footer], 0xFFFF))
    else:
        for section in (block, table):
            checksum = gen5.block_crc(updated, section)
            for offset in set(section[2:]):
                struct.pack_into('<H', updated, offset, checksum)
    return updated


def write_file(path, data, suffix):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + suffix, delete=False) as stream:
        result = Path(stream.name)
        try:
            os.fchmod(stream.fileno(), path.stat().st_mode & 0o777)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except OSError:
            result.unlink(missing_ok=True)
            raise
    return result


def emulator_running():
    for comm in Path('/proc').glob('[0-9]*/comm'):
        try:
            name = comm.read_text().lower()
        except OSError:
            continue
        if re.search(r'banana.?ds|drastic|melonds|retroarch|pokedaisy-linux', name):
            return True
    return False


def clean(text):
    return ''.join(c if 32 <= ord(c) < 127 else '?' for c in text)


def run(action, generation, *args):
    generation = int(generation)
    games = {path.resolve(): profile for path, profile in nds.matches(generation)}
    if action == 'list':
        for path, profile in games.items():
            if '\n' in str(path) or '\t' in str(path):
                continue
            try:
                trainer = nds.records(path.read_bytes(), profile, gen4, gen5, skip_bad_eggs=True)[0]
            except (ValueError, OSError, struct.error):
                trainer = ''
            print(profile[1].title(), path, clean(trainer), sep='\t')
        return
    path = Path(args[0])
    if path not in games:
        raise ValueError('The selected game and save no longer match.')
    original = path.read_bytes()
    profile = games[path]
    trainer, _, _, records = nds.records(original, profile, gen4, gen5, skip_bad_eggs=True)
    digest = hashlib.sha256(original).hexdigest()
    if action == 'read':
        print(digest, clean(trainer), sep='\t')
        for record in records:
            base = [0] * 6 if record['form'] else nds.data()[str(generation)][record['species']][:6]
            fields = [record['box'], record['slot'], record['species'], record['level'],
                      record['nature_index'], int(record['egg']), *record['evs'], *record['ivs'], *base]
            print(*fields, clean(record['name']), sep='\t')
        return
    if action != 'apply':
        raise ValueError('Unknown EV editor action.')
    _, expected, box, slot, *values = args
    if digest != expected:
        raise ValueError('Save changed. Reopen it before editing.')
    if emulator_running():
        raise ValueError('Close the game before applying.')
    record = next((mon for mon in records if (mon['box'], mon['slot']) == (int(box), int(slot))), None)
    if record is None:
        raise ValueError('The selected slot is empty.')
    evs = list(map(int, values))
    updated = prepare(original, profile, record, evs)
    verified = nds.records(updated, profile, gen4, gen5, skip_bad_eggs=True)[3]
    if next(mon['evs'] for mon in verified if mon['key'] == record['key']) != evs:
        raise ValueError('The prepared save did not pass verification.')
    write_file(path, original, '.ev-backup.')
    temp = write_file(path, updated, '.ev-edit.')
    try:
        if path.read_bytes() != original or emulator_running():
            raise ValueError('Save changed. Reopen it before editing.')
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    print('EVs saved. Original backed up.')


if __name__ == '__main__':
    try:
        run(*sys.argv[1:])
    except (ValueError, OSError, struct.error) as error:
        sys.exit(str(error))
