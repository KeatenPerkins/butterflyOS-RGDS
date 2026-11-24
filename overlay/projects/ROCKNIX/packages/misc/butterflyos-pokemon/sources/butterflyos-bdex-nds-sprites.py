# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract Gen 4 and Gen 5 front sprites from a matching local Nintendo DS ROM."""

from functools import lru_cache
import struct
import zlib

# Archive layout and sprite cipher documented by magical/pokemon-nds-sprites.
ARCHIVES = {
    b'ADAE': ('poketool/pokegra/pokegra.narc', True),
    b'APAE': ('poketool/pokegra/pokegra.narc', True),
    b'CPUE': ('poketool/pokegra/pl_pokegra.narc', False),
    b'IPKE': ('a/0/0/4', False), b'IPGE': ('a/0/0/4', False),
    b'IRBO': ('a/0/0/4', False), b'IRAO': ('a/0/0/4', False),
    b'IREO': ('a/0/0/4', False), b'IRDO': ('a/0/0/4', False),
}


def read_archive(path, expected_code):
    with path.open('rb') as rom:
        header = rom.read(0x50)
        if header[12:16] != expected_code:
            raise ValueError('Sprite ROM changed.')
        fnt_at, fnt_size, fat_at, fat_size = struct.unpack_from('<4I', header, 0x40)
        if not 8 <= fnt_size <= 0x100000 or not 8 <= fat_size <= 0x100000:
            raise ValueError('Invalid Nintendo DS file table.')
        rom.seek(fnt_at)
        names = rom.read(fnt_size)
        rom.seek(fat_at)
        files = rom.read(fat_size)
        archive_name, reverse = ARCHIVES[expected_code]
        folder = 0xF000
        for part in archive_name.split('/'):
            offset, file_id = struct.unpack_from('<IH', names, (folder & 0xFFF) * 8)
            while offset < len(names):
                entry = names[offset]
                offset += 1
                if not entry:
                    break
                length = entry & 127
                name = names[offset:offset + length]
                offset += length
                if entry & 128:
                    folder = struct.unpack_from('<H', names, offset)[0]
                    offset += 2
                    if name == part.encode():
                        break
                else:
                    if name == part.encode():
                        start, end = struct.unpack_from('<II', files, file_id * 8)
                        if not 0 < end - start <= 0x2000000:
                            raise ValueError('Invalid sprite archive length.')
                        rom.seek(start)
                        return rom.read(end - start), reverse
                    file_id += 1
            else:
                raise ValueError('Incomplete Nintendo DS file table.')
            if not entry:
                break
    raise ValueError('The ROM sprite archive was not found.')


@lru_cache(maxsize=3)
def archive(path, code, stamp):
    raw, reverse = read_archive(path, code)
    if raw[:4] != b'NARC' or raw[16:20] != b'BTAF':
        raise ValueError('Invalid sprite archive.')
    table_size, count = struct.unpack_from('<IH', raw, 20)
    names_at = 16 + table_size
    data_at = names_at + struct.unpack_from('<I', raw, names_at + 4)[0]
    if raw[data_at:data_at + 4] != b'GMIF' or 28 + 8 * count > names_at:
        raise ValueError('Invalid sprite archive member table.')
    return raw, count, data_at + 8, reverse


def decompress_sprite(data):
    """Decompress a Nintendo LZ11 sprite member with a bounded output size."""
    if data[:1] != b'\x11':
        return data
    size = int.from_bytes(data[1:4], 'little')
    if not 48 <= size <= 0x10000:
        raise ValueError('Invalid compressed sprite size.')
    out = bytearray()
    cursor = 4
    try:
        while len(out) < size:
            flags = data[cursor]
            cursor += 1
            for bit in range(7, -1, -1):
                if flags & (1 << bit):
                    first = data[cursor]
                    cursor += 1
                    length = first >> 4
                    if length == 0:
                        length = ((first & 15) << 4 | data[cursor] >> 4) + 0x11
                        first = data[cursor]
                        cursor += 1
                    elif length == 1:
                        length = ((first & 15) << 12 | data[cursor] << 4 | data[cursor + 1] >> 4) + 0x111
                        first = data[cursor + 1]
                        cursor += 2
                    else:
                        length += 1
                    distance = (((first & 15) << 8) | data[cursor]) + 1
                    cursor += 1
                    if distance > len(out) or len(out) + length > size:
                        raise ValueError('Invalid compressed sprite back-reference.')
                    for _ in range(length):
                        out.append(out[-distance])
                else:
                    out.append(data[cursor])
                    cursor += 1
                if len(out) == size:
                    return out
    except IndexError:
        raise ValueError('Truncated compressed sprite.') from None
    return out


def palette_colors(palette):
    if palette[:4] != b'RLCN' or len(palette) < 72:
        return None
    return [bytes(((value >> shift) & 31) * 255 // 31 for shift in (0, 5, 10))
            + (b'\xff' if i else b'\0')
            for i, value in enumerate(struct.unpack_from('<16H', palette, 40))]


def gen5_front(member, species, shiny, female):
    first = species * 20
    colors = palette_colors(member(first + 18 + int(bool(shiny))))
    if not colors:
        return None
    image = decompress_sprite(member(first + 1) if female else b'')
    if not image:
        image = decompress_sprite(member(first))
    if not image:
        image = decompress_sprite(member(first + 1))
    if image[:4] != b'RGCN' or len(image) < 48:
        return None
    height, width = struct.unpack_from('<HH', image, 24)
    if (width, height) != (12, 12) or len(image) < 48 + 4608:
        return None
    # The 96x96 canvas is stored as four tile groups, not one tile grid.
    rows = [colors[0]] * (96 * 96)
    base = 0
    for left, top, width, height in ((0, 0, 64, 64), (64, 0, 32, 64),
                                     (0, 64, 64, 32), (64, 64, 32, 32)):
        for y in range(height):
            for x in range(width):
                pixel = base + ((y // 8) * (width // 8) + x // 8) * 64 + (y % 8) * 8 + x % 8
                value = (image[48 + pixel // 2] >> (4 * (pixel % 2))) & 15
                rows[(top + y) * 96 + left + x] = colors[value]
        base += width * height
    pixels = b''.join(rows)
    return (96, 96, pixels) if any(pixels[3::4]) else None


def front_sprite(path, code, species, shiny=False, female=False):
    raw, count, data, reverse = archive(path, code, path.stat().st_mtime_ns)
    def member(index):
        if not 0 <= index < count:
            return b''
        start, end = struct.unpack_from('<II', raw, 28 + index * 8)
        return raw[data + start:data + end]

    if code.startswith(b'IR'):
        return gen5_front(member, species, shiny, female)
    first = species * 6
    indexes = (2, 3) if female else (3, 2)
    colors = palette_colors(member(first + 4 + int(bool(shiny))))
    if not colors:
        return None
    for index in indexes:
        image = member(first + index)
        if image[:4] != b'RGCN' or len(image) < 6448:
            continue
        words = list(struct.unpack_from('<3200H', image, 48))
        order = range(len(words) - 1, -1, -1) if reverse else range(len(words))
        seed = words[order[0]]
        for i in order:
            words[i] ^= seed
            seed = (seed * 0x41C64E6D + 0x6073) & 0xFFFF
        # The 160x80 image contains two 80x80 animation frames.
        pixels = b''.join(colors[(words[y * 40 + x // 4] >> (4 * (x % 4))) & 15]
                          for y in range(80) for x in range(80))
        if any(pixels[3::4]):
            return 80, 80, pixels
    return None


def find_roms(roots, games, generation=4):
    found = {}
    for root in roots:
        for path in sorted(root.rglob('*')):
            if path.suffix.lower() != '.nds' or not path.is_file():
                continue
            try:
                with path.open('rb') as rom:
                    rom.seek(12)
                    code = rom.read(4)
                if code in ARCHIVES and games[code][0] == generation:
                    found.setdefault(games[code][1], (path, code))
            except OSError:
                continue
    return found


def encode_png(image):
    width, height, rgba = image
    def chunk(tag, payload):
        return (struct.pack('>I', len(payload)) + tag + payload
                + struct.pack('>I', zlib.crc32(tag + payload) & 0xFFFFFFFF))
    stride = width * 4
    scanlines = b''.join(b'\0' + rgba[y * stride:(y + 1) * stride] for y in range(height))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(scanlines)) + chunk(b'IEND', b''))
