#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""ButterflyOS Bdraw for the RG DS Plus."""
import colorsys
import ctypes as C
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import time

from canvas import Canvas, HEIGHT, PAPER, PITCH, PNG_MAGIC, WIDTH

sys.path.insert(0, '/usr/share/lowerdeck')
import sdl2 as sdl

SW, SH = 1024, 768
BOARD = (112, 0, 800, 600)
ART = Path('/storage/media/Drawings')
TOP, BOTTOM = 'ButterflyOS Bdraw', 'ButterflyOS Bdraw Bottom'
BACKGROUND = (8, 19, 38, 255)
BUTTON = (26, 49, 77, 255)
SELECTED = (32, 116, 138, 255)
TEXT = (239, 247, 255, 255)
PALETTE = [bytes.fromhex(code + 'ff') for code in (
    '151b2b', 'ffffff', 'e65168', 'f7a342', 'f6da57', '42b97c',
    '29c5d7', '4d83e8', '9062de', 'f08cc6', '85543c', '858fa1')]
def hue(index, count, saturation=1., value=1.):
    return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(index / count, saturation, value)) + (255,)


SIZE_TRACK = (374, 669, 616, 56)
RGBA32 = 0x16762004  # SDL_PIXELFORMAT_ABGR8888 on little-endian ARM


def bind(name, returns, *args):
    function = getattr(sdl._sdl, name)
    function.restype, function.argtypes = returns, args
    return function


def hit(rect, x, y):
    left, top, width, height = rect
    return left <= x < left + width and top <= y < top + height


def sway(*args):
    result = subprocess.run(['swaymsg', '-r', *args], capture_output=True, text=True, timeout=3)
    if not result.stdout:
        raise RuntimeError(result.stderr.strip() or 'Sway IPC is unavailable')
    return json.loads(result.stdout)


def place_windows():
    state = Path('/storage/.config/sway/butterflyos-touch')
    screens = [(title, (state / output).read_text().strip())
               for title, output in ((TOP, 'primary'), (BOTTOM, 'secondary'))]
    if not all(name and all(c.isascii() and (c.isalnum() or c in '-_') for c in name)
               for _, name in screens) or screens[0][1] == screens[1][1]:
        raise RuntimeError('Two active RG DS Plus displays are required')
    def windows(node):
        if node.get('pid') == os.getpid() and node.get('name') in (TOP, BOTTOM):
            yield node['name'], node['id']
        for child in node.get('nodes', []) + node.get('floating_nodes', []):
            yield from windows(child)

    deadline = time.monotonic() + 2
    while True:
        ids = dict(windows(sway('-t', 'get_tree')))
        if all(title in ids for title, _ in screens):
            break
        if time.monotonic() >= deadline:
            raise RuntimeError('Could not find drawing windows')
        time.sleep(.04)

    for title, output in screens:
        result = sway(f'[con_id={ids[title]}]', 'floating enable,',
                      'move container to output', output + ',', 'fullscreen enable')
        if not result or not all(item.get('success') for item in result):
            raise RuntimeError('Could not place drawing windows')
    result = sway(f'[con_id={ids[BOTTOM]}]', 'focus')
    if not result or not all(item.get('success') for item in result):
        raise RuntimeError('Could not focus the drawing canvas')


class Screen:
    def __init__(self, title):
        self.window = sdl.CreateWindow(title.encode(), sdl.WINDOWPOS_UNDEFINED,
                                       sdl.WINDOWPOS_UNDEFINED, SW, SH, sdl.WINDOW_BORDERLESS)
        if not self.window:
            raise RuntimeError(sdl.error())
        self.renderer = sdl.CreateRenderer(self.window, -1, 0)
        if not self.renderer:
            raise RuntimeError(sdl.error())
        bind('SDL_RenderSetLogicalSize', C.c_int, C.c_void_p, C.c_int, C.c_int)(self.renderer, SW, SH)
        self.id = bind('SDL_GetWindowID', C.c_uint32, C.c_void_p)(self.window)
        self.texture = bind('SDL_CreateTexture', C.c_void_p, C.c_void_p, C.c_uint32,
                            C.c_int, C.c_int, C.c_int)(self.renderer, RGBA32, 1, WIDTH, HEIGHT)
        if not self.texture:
            raise RuntimeError(sdl.error())
        self.labels = {}
        fonts = list(Path('/usr/share/fonts').rglob('DejaVuSansCondensed.ttf'))
        fonts += list(Path('/usr/share/fonts').rglob('DejaVuSans.ttf'))
        fonts += list(Path('/usr/share/fonts').rglob('LiberationSans-Regular.ttf'))
        self.font = sdl.TTF_OpenFont(os.fsencode(fonts[0]), 26) if fonts else None
        if not self.font:
            raise RuntimeError('Bdraw needs a system font')

    def box(self, rect, color):
        sdl.SetRenderDrawColor(self.renderer, *color)
        sdl.RenderFillRect(self.renderer, C.byref(sdl.Rect(*rect)))

    def text(self, text, x, y):
        if text not in self.labels:
            surface = sdl.TTF_RenderUTF8_Blended(self.font, text.encode(), sdl.Color(*TEXT))
            if not surface:
                return
            texture = sdl.CreateTextureFromSurface(self.renderer, surface)
            width, height = surface.contents.w, surface.contents.h
            sdl.FreeSurface(surface)
            if not texture:
                return
            if len(self.labels) >= 64:
                obsolete, _, _ = self.labels.pop(next(iter(self.labels)))
                sdl.DestroyTexture(obsolete)
            self.labels[text] = texture, width, height
        texture, width, height = self.labels[text]
        sdl.RenderCopy(self.renderer, texture, None, C.byref(sdl.Rect(x, y, width, height)))

    def draw_art(self, pixels, rect):
        update = bind('SDL_UpdateTexture', C.c_int, C.c_void_p, C.c_void_p, C.c_void_p, C.c_int)
        buffer = (C.c_ubyte * len(pixels)).from_buffer(pixels)
        if update(self.texture, None, buffer, PITCH):
            raise RuntimeError(sdl.error())
        sdl.RenderCopy(self.renderer, self.texture, None, C.byref(sdl.Rect(*rect)))

    def close(self):
        for texture, _, _ in self.labels.values():
            sdl.DestroyTexture(texture)
        sdl.TTF_CloseFont(self.font)
        sdl.DestroyRenderer(self.renderer)
        sdl.DestroyWindow(self.window)


def load_png(path):
    with path.open('rb') as stream:
        header = stream.read(24)
    if (path.is_symlink() or path.stat().st_size > 4 * 1024 * 1024 or len(header) != 24 or
            header[:8] != PNG_MAGIC or header[12:16] != b'IHDR' or
            struct.unpack('>II', header[16:]) != (WIDTH, HEIGHT)):
        raise ValueError('Choose a PNG saved by Bdraw')
    surface = sdl.IMG_Load(os.fsencode(path))
    if not surface:
        raise RuntimeError('Could not load this drawing')
    convert = bind('SDL_ConvertSurfaceFormat', C.POINTER(sdl.Surface), C.POINTER(sdl.Surface),
                   C.c_uint32, C.c_uint32)
    converted = convert(surface, RGBA32, 0)
    sdl.FreeSurface(surface)
    if not converted:
        raise RuntimeError('Could not read the drawing pixels')
    try:
        data = converted.contents
        return b''.join(C.string_at(data.pixels + y * data.pitch, PITCH) for y in range(HEIGHT))
    finally:
        sdl.FreeSurface(converted)


class Drawing:
    def __init__(self, top, bottom):
        self.top, self.bottom = top, bottom
        self.canvas = Canvas()
        self.tool, self.color = 'Pencil', PALETTE[0]
        self.radii = {'Pencil': 1, 'Brush': 5, 'Eraser': 10}
        self.sizing = False
        self.rgb = None
        self.stroke = None
        self.running = True
        self.redraw = True
        self.gallery = None
        self.page = 0
        self.pending = None
        self.status = 'Draw with the stylus'
        self.buttons = []

    def button(self, rect, text, action, selected=False):
        self.bottom.box(rect, SELECTED if selected else BUTTON)
        self.bottom.text(text, rect[0] + 12, rect[1] + 12)
        self.buttons.append((rect, action))

    def draw(self):
        self.top.draw_art(self.canvas.pixels, (0, 0, SW, SH))
        sdl.RenderPresent(self.top.renderer)
        self.bottom.box((0, 0, SW, SH), BACKGROUND)
        self.buttons.clear()
        if self.pending:
            self.bottom.text('Discard unsaved changes?', 220, 240)
            self.button((220, 314, 250, 64), 'Keep drawing', self.cancel)
            self.button((540, 314, 250, 64), 'Discard', self.confirm)
        elif self.rgb is not None:
            self.picker()
        elif self.gallery is not None:
            self.bottom.text('Load drawing', 40, 25)
            for index, path in enumerate(self.gallery[self.page * 7:(self.page + 1) * 7]):
                self.button((40, 73 + index * 80, 944, 60), path.stem,
                            lambda path=path: self.guard(lambda: self.load(path)))
            self.button((40, 642, 160, 54), 'Back', self.cancel)
            if self.page:
                self.button((240, 642, 180, 54), 'Previous', lambda: self.turn(-1))
            if (self.page + 1) * 7 < len(self.gallery):
                self.button((450, 642, 160, 54), 'Next', lambda: self.turn(1))
            self.bottom.text(self.status, 40, 719)
        else:
            self.bottom.draw_art(self.canvas.pixels, BOARD)
            for index, label in enumerate(('Pencil', 'Brush', 'Eraser', None,
                                           'Undo', 'New', 'Save', 'Load', 'Exit')):
                x = 9 + 112 * index
                if label is None:
                    for i in range(36):
                        self.bottom.box((x + i * 3, 606, 3, 54), hue(i, 36))
                    self.bottom.box((x + 22, 613, 64, 40), TEXT)
                    self.bottom.box((x + 25, 616, 58, 34), self.color)
                    self.buttons.append(((x, 606, 108, 54), self.open_picker))
                else:
                    self.button((x, 606, 108, 54), label,
                                lambda index=index: self.toolbar(index), label == self.tool)
            radius = self.radii[self.tool]
            self.bottom.text(f'{self.tool} size   {2 * radius + 1} px', 20, 680)
            self.bottom.box((374, 691, 616, 12), BUTTON)
            width = round(radius * 616 / 24)
            self.bottom.box((374, 691, width, 12), SELECTED)
            self.bottom.box((362 + width, 674, 24, 46), TEXT)
            self.bottom.text(self.status, 20, 730)
        sdl.RenderPresent(self.bottom.renderer)

    def resize(self, x):
        self.radii[self.tool] = min(24, max(0, round((x - SIZE_TRACK[0]) * 24 / SIZE_TRACK[2])))

    def open_picker(self):
        self.rgb = list(self.color[:3])
        self.channel = 0
        self.entry = ''

    def select_channel(self, index):
        self.channel = index
        self.entry = ''

    def preset(self, color):
        self.rgb = list(color[:3])
        self.entry = ''

    def digit(self, key):
        if key == 'Clear':
            self.entry = ''
        elif key == 'Del':
            self.entry = self.entry[:-1]
        else:
            candidate = self.entry + key
            if int(candidate) > 255:
                return
            self.entry = str(int(candidate))
        self.rgb[self.channel] = int(self.entry or '0')

    def apply_color(self):
        self.color = bytes(self.rgb + [255])
        self.rgb = None
        if self.tool == 'Eraser':
            self.tool = 'Pencil'

    def picker(self):
        self.bottom.text('Bdraw   /   Choose a color', 26, 20)
        self.bottom.text('Tap R, G or B to enter 0–255', 625, 20)
        for row in range(8):
            for col in range(12):
                if row == 7:
                    color = PALETTE[col]
                else:
                    color = hue(col, 12, min(1, (row + 1) / 4), 1 - max(0, row - 3) * .2)
                rect = (24 + col * 48, 78 + row * 64, 45, 60)
                self.bottom.box(rect, color)
                self.buttons.append((rect, lambda c=color: self.preset(c)))
        self.bottom.box((24, 613, 320, 112), (*self.rgb, 255))
        self.bottom.text('#' + bytes(self.rgb).hex().upper(), 380, 650)
        for i, letter in enumerate('RGB'):
            self.button((624 + i * 126, 78, 120, 68), f'{letter} {self.rgb[i]}',
                        lambda i=i: self.select_channel(i), i == self.channel)
        for i, key in enumerate(list('123456789') + ['Clear', '0', 'Del']):
            self.button((624 + i % 3 * 126, 164 + i // 3 * 106, 120, 98), key,
                        lambda key=key: self.digit(key))
        self.button((624, 613, 177, 112), 'Cancel', self.cancel)
        self.button((814, 613, 182, 112), 'Use color', self.apply_color, True)

    def turn(self, difference):
        self.page += difference

    def cancel(self):
        if self.pending:
            self.pending = None
        elif self.rgb is not None:
            self.rgb = None
        else:
            self.gallery = None
            self.status = 'Draw with the stylus'

    def confirm(self):
        action, self.pending = self.pending, None
        action()

    def guard(self, action):
        if self.canvas.dirty:
            self.pending = action
        else:
            action()

    def quit(self):
        self.running = False

    def new(self):
        self.canvas.replace(PAPER * (WIDTH * HEIGHT))
        self.status = 'New drawing'

    def save(self):
        self.status = 'Saved ' + self.canvas.save(ART).stem

    def load(self, path):
        self.canvas.replace(load_png(path))
        self.gallery = None
        self.status = 'Loaded ' + path.stem

    def show_gallery(self):
        self.gallery = sorted((p for p in ART.glob('Drawing-*.png') if p.is_file() and not p.is_symlink()),
                              reverse=True)
        self.page = 0
        self.status = 'Choose a saved drawing' if self.gallery else 'No saved drawings yet'

    def toolbar(self, index):
        if index < 3:
            self.tool = ('Pencil', 'Brush', 'Eraser')[index]

        else:
            actions = (self.canvas.undo, lambda: self.guard(self.new), self.save,
                       self.show_gallery, lambda: self.guard(self.quit))
            actions[index - 4]()

    @staticmethod
    def point(x, y):
        return (min(WIDTH - 1, max(0, (x - BOARD[0]) * WIDTH // BOARD[2])),
                min(HEIGHT - 1, max(0, (y - BOARD[1]) * HEIGHT // BOARD[3])))

    def draw_to(self, point):
        radius = self.radii[self.tool]
        self.canvas.stroke(self.stroke, point, radius, PAPER if self.tool == 'Eraser' else self.color)
        self.stroke = point

    def handle(self, event):
        if event.type == sdl.EVENT_QUIT:
            self.guard(self.quit)
        elif event.type == 0x200:
            self.redraw = True
            window_event = event.data[12]
            if window_event == 13:  # SDL_WINDOWEVENT_FOCUS_LOST
                self.sizing = False
                self.stroke = None
            elif window_event == 14:  # SDL_WINDOWEVENT_CLOSE
                self.guard(self.quit)
            return
        elif event.type == 0x300 and struct.unpack_from('<i', bytes(event.data), 20)[0] == 27:
            if self.pending or self.gallery is not None or self.rgb is not None:
                self.cancel()
            else:
                self.guard(self.quit)
        elif event.type in (0x401, 0x402):
            mouse = C.cast(C.byref(event), C.POINTER(sdl.MouseButtonEvent)).contents
            if mouse.windowID != self.bottom.id or mouse.button != 1:
                return
            if event.type == 0x402:
                self.sizing = False
                self.stroke = None
                return
            editing = not self.pending and self.gallery is None and self.rgb is None
            if editing and hit(SIZE_TRACK, mouse.x, mouse.y):
                self.sizing = True
                self.resize(mouse.x)
            elif editing and hit(BOARD, mouse.x, mouse.y):
                self.canvas.checkpoint()
                self.stroke = self.point(mouse.x, mouse.y)
                self.draw_to(self.stroke)
            else:
                for rect, action in self.buttons:
                    if hit(rect, mouse.x, mouse.y):
                        action()
                        break
        elif event.type == 0x400 and (self.sizing or self.stroke is not None):
            mouse = C.cast(C.byref(event), C.POINTER(sdl.MouseMotionEvent)).contents
            if mouse.windowID != self.bottom.id or not mouse.state & 1:
                self.sizing = False
                self.stroke = None
                return
            if self.sizing:
                self.resize(mouse.x)
            else:
                self.draw_to(self.point(mouse.x, mouse.y))
        else:
            return
        self.redraw = True

    def run(self):
        event = sdl.Event()
        wait = bind('SDL_WaitEventTimeout', C.c_int, C.POINTER(sdl.Event), C.c_int)
        self.draw()
        place_windows()
        while self.running:
            if wait(C.byref(event), 40):
                # Bound each batch so sustained stylus motion cannot starve the preview.
                for _ in range(96):
                    try:
                        self.handle(event)
                    except (OSError, ValueError, RuntimeError) as error:
                        self.status = str(error)[:62]
                        self.redraw = True
                    # Rebuild hit targets before accepting another tap.
                    if (not self.running or event.type == 0x401 or
                            not sdl.PollEvent(C.byref(event))):
                        break
            if self.redraw and self.running:
                self.redraw = False
                self.draw()


def main():
    if os.environ.get('BTOOLS_PLATFORM', 'rgds-plus') != 'rgds-plus':
        raise SystemExit('Bdraw requires the RG DS Plus')
    os.environ['SDL_VIDEO_WAYLAND_WMCLASS'] = 'butterflyos-drawing'
    sdl.SetHint(b'SDL_TOUCH_MOUSE_EVENTS', b'1')
    sdl.SetHint(b'SDL_MOUSE_TOUCH_EVENTS', b'0')
    sdl.SetHint(b'SDL_RENDER_SCALE_QUALITY', b'1')
    if sdl.Init(sdl.INIT_VIDEO | sdl.INIT_EVENTS):
        raise RuntimeError(sdl.error())
    screens = []
    try:
        if sdl.TTF_Init() != 0:
            raise RuntimeError(sdl.error())
        sdl._sdl.SDL_ShowCursor(0)
        screens.append(Screen(TOP))
        screens.append(Screen(BOTTOM))
        Drawing(*screens).run()
    finally:
        for screen in reversed(screens):
            screen.close()
        sdl.TTF_Quit()
        sdl.Quit()


if __name__ == '__main__':
    main()
