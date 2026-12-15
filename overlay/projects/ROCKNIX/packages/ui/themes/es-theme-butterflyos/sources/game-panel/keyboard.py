"""Touch keyboard layout and Linux virtual input for the RetroArch game panel."""
import fcntl
import os
import struct
import time

COMPUTER_SYSTEMS = {
    'amiga', 'amstradcpc', 'apple2', 'atari800', 'atarist', 'bbcmicro', 'c128', 'c16', 'c64',
    'dos', 'macintosh', 'msx', 'msx2', 'pc', 'pc88', 'pc98', 'pet', 'plus4', 'scummvm',
    'ti99', 'vic20', 'x68000', 'zmachine', 'zx81', 'zxspectrum',
}
COMPUTER_CORES = ('dosbox', 'vice', 'fuse', 'cap32', 'crocods', 'puae', 'bluemsx', 'fmsx')


def computer_keyboard(platform, core):
    return platform.lower() in COMPUTER_SYSTEMS or os.path.basename(core).lower().startswith(COMPUTER_CORES)


def row(labels, start):
    return [(label, start + i, 1) for i, label in enumerate(labels)]


ROWS = (
    [('Esc', 1, 1), *row([f'F{i}' for i in range(1, 11)], 59), ('F11', 87, 1), ('F12', 88, 1)],
    [('`', 41, 1), *row('1234567890-=', 2), ('Delete', 111, 1.3)],
    [('Tab', 15, 1.3), *row('QWERTYUIOP[]', 16), ('\\', 43, 1)],
    [('Caps', 58, 1.4), *row("ASDFGHJKL;'", 30), ('Enter', 28, 1.7)],
    [('Shift', 42, 1.7), *row('ZXCVBNM,./', 44), ('Backspace', 14, 1.9)],
    [('Ctrl', 29, 1.3), ('Alt', 56, 1.3), ('Space', 57, 4),
     ('Insert', 110, 1.1), ('Home', 102, 1.1), ('End', 107, 1.1)],
    [('PgUp', 104, 1.2), ('PgDn', 109, 1.2), ('Left', 105, 1),
     ('Down', 108, 1), ('Up', 103, 1), ('Right', 106, 1)],
)
MODIFIERS = {29, 42, 56}
SHIFT_LABELS = dict(zip('1234567890-=[];', '!@#$%^&*()_+{}:'))
SHIFT_LABELS.update({"`": "~", "'": '"', '\\': '|', ',': '<', '.': '>', '/': '?'})


# Emulated key names keyed by the Linux input codes each core expects.
CORE_LABELS = {
    'vice': {1: ('RUN/STOP', 1.6), 14: ('DEL', 1.9),
             104: ('RESTORE', 1.4), 102: ('CLR/HOME', 1.4)},
    'plus4': {1: ('RUN/STOP', 1.6), 14: ('DEL', 1.9), 102: ('CLR/HOME', 1.4)},
    'cap32': {56: ('COPY', 1.3)},
    'fuse': {42: ('CAPS SHIFT', 1.9), 29: ('SYM SHIFT', 1.7)},
    'atari800': {60: ('OPTION', 1.45), 61: ('SELECT', 1.45),
                 62: ('START', 1.35), 64: ('HELP', 1.15)},
    'puae': {110: ('HELP', 1.1)},
    'bluemsx': {56: ('GRAPH', 1.3), 107: ('STOP', 1.1), 104: ('SELECT', 1.3)},
}
CORE_EXTRA_KEYS = {
    'puae': (('L Amiga', 125, 1.35), ('R Amiga', 126, 1.35)),
    'hatari': (('UNDO', 70, 1.2),),
}


def keyboard_profile(core):
    name = os.path.basename(core).lower()
    if name.startswith(('vice_x64', 'vice_x128', 'vice_xvic', 'vice_xscpu64')):
        return 'vice'
    if name.startswith('vice_xplus4'):
        return 'plus4'
    if name.startswith('vice'):
        return ''
    return next((prefix for prefix in CORE_LABELS.keys() | CORE_EXTRA_KEYS.keys()
                 if name.startswith(prefix)), '')


def modifiers(profile):
    if profile == 'cap32':
        return MODIFIERS - {56}
    if profile == 'puae':
        return MODIFIERS | {125, 126}
    return MODIFIERS


def keys(profile=''):
    labels = CORE_LABELS.get(profile, {})
    rows = (*ROWS[:-1], [*ROWS[-1], *CORE_EXTRA_KEYS.get(profile, ())])
    for i, items in enumerate(rows):
        items = [(labels.get(code, (label, weight)), code) for label, code, weight in items]
        total = sum(weight for (_, weight), _ in items)
        unit = min(1000 / total, 120)
        left = (1024 - total * unit) / 2
        for (label, weight), code in items:
            width = weight * unit
            yield label, code, (round(left), 84 + i * 96, round(left + width) - round(left) - 5, 90)
            left += width


class VirtualKeyboard:
    def __init__(self, layout):
        self.fd = os.open('/dev/uinput', os.O_WRONLY | os.O_CLOEXEC)
        try:
            # UI_SET_EVBIT, UI_SET_KEYBIT, UI_DEV_SETUP, UI_DEV_CREATE.
            fcntl.ioctl(self.fd, 0x40045564, 1)
            for _, code, _ in layout:
                fcntl.ioctl(self.fd, 0x40045565, code)
            setup = struct.pack('HHHH80sI', 0x03, 0x1209, 0xB057, 1, b'ButterflyOS Touch Keyboard', 0)
            fcntl.ioctl(self.fd, 0x40005503 | (len(setup) << 16), setup)
            fcntl.ioctl(self.fd, 0x5501)
        except BaseException:
            os.close(self.fd)
            raise
        self.ready_at = time.monotonic() + .35
        self.held = []

    def events(self, codes, value):
        packet = b''.join(struct.pack('llHHi', 0, 0, 1, code, value) for code in codes)
        os.write(self.fd, packet + struct.pack('llHHi', 0, 0, 0, 0, 0))

    def press(self, code, modifiers):
        time.sleep(max(0, self.ready_at - time.monotonic()))
        self.held = [*sorted(modifiers), code]
        self.events(self.held, 1)
        try:
            time.sleep(.07)
        finally:
            self.events(reversed(self.held), 0)
            self.held.clear()

    def close(self):
        try:
            if self.held:
                self.events(reversed(self.held), 0)
            fcntl.ioctl(self.fd, 0x5502)
        finally:
            os.close(self.fd)
