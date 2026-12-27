# SPDX-License-Identifier: GPL-2.0-or-later
"""Drawing pixels, bounded undo history, and portable artwork persistence."""
from collections import deque
from datetime import datetime
from pathlib import Path
import math
import struct
import tempfile
import uuid
import zlib

WIDTH, HEIGHT = 512, 384
PITCH = WIDTH * 4
PAPER = bytes((255, 255, 255, 255))
PNG_MAGIC = b'\x89PNG\r\n\x1a\n'


class Canvas:
    def __init__(self):
        self.pixels = bytearray(PAPER * (WIDTH * HEIGHT))
        self.undo_stack = deque(maxlen=8)
        self.saved = bytes(self.pixels)

    @property
    def dirty(self):
        return self.pixels != self.saved

    def checkpoint(self):
        self.undo_stack.append(bytes(self.pixels))

    def undo(self):
        if self.undo_stack:
            self.pixels[:] = self.undo_stack.pop()

    def replace(self, pixels):
        if len(pixels) != len(self.pixels):
            raise ValueError('Unexpected canvas size')
        self.pixels[:] = pixels
        self.saved = bytes(pixels)
        self.undo_stack.clear()

    def stroke(self, start, end, radius, color):
        dx, dy = end[0] - start[0], end[1] - start[1]
        steps = max(abs(dx), abs(dy), 1)
        offsets = [(dy, math.isqrt(radius * radius - dy * dy))
                   for dy in range(-radius, radius + 1)]
        previous = None
        for step in range(steps + 1):
            x, y = round(start[0] + dx * step / steps), round(start[1] + dy * step / steps)
            if (x, y) == previous:
                continue
            previous = (x, y)
            for offset, half in offsets:
                row = y + offset
                if 0 <= row < HEIGHT:
                    left, right = max(x - half, 0), min(x + half + 1, WIDTH)
                    if left < right:
                        position = row * PITCH + left * 4
                        self.pixels[position:position + (right - left) * 4] = color * (right - left)

    def save(self, directory):
        directory.mkdir(parents=True, exist_ok=True)
        name = datetime.now().strftime('Drawing-%Y%m%d-%H%M%S-') + uuid.uuid4().hex[:6] + '.png'
        path = directory / name
        pixels = bytes(self.pixels)
        rows = b''.join(b'\0' + pixels[offset:offset + PITCH]
                        for offset in range(0, len(pixels), PITCH))

        def chunk(kind, payload):
            block = kind + payload
            return struct.pack('>I', len(payload)) + block + struct.pack('>I', zlib.crc32(block))

        with tempfile.NamedTemporaryFile(dir=directory, prefix='.drawing-', delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(PNG_MAGIC + chunk(b'IHDR', struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, 6, 0, 0, 0))
                             + chunk(b'IDAT', zlib.compress(rows, 3)) + chunk(b'IEND', b''))
                stream.close()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
        self.saved = pixels
        return path
