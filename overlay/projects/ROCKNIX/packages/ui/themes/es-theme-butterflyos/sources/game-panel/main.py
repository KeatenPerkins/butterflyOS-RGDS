#!/usr/bin/python3
"""Touch controls for a running RetroArch game on the RG DS Plus lower screen."""
import argparse
import ctypes
import os
from pathlib import Path
import queue
import signal
import socket
import subprocess
import sys
import threading
import time

sys.path.insert(0, '/usr/share/lowerdeck')
import sdl2 as sdl

from keyboard import SHIFT_LABELS, VirtualKeyboard, computer_keyboard, keyboard_profile, keys, modifiers

WIDTH, HEIGHT = 1024, 768
BG = (8, 19, 38, 255)
PANEL = (18, 41, 72, 255)
ACCENT = (16, 217, 255, 255)
TEXT = (235, 242, 255, 255)
MUTED = (160, 184, 212, 255)
KEYBOARD_TAB = (650, 697, 150, 52)
KEYBOARD_BACK = (802, 20, 190, 53)
BUTTONS = [('Menu', 'M', 'MENU_TOGGLE'), ('Fast-forward', 'M + R1', 'FAST_FORWARD'),
           ('FPS counter', 'M + X', 'FPS_TOGGLE'), ('Save state', 'M + R2', 'SAVE_STATE'),
           ('Load state', 'M + L1', 'LOAD_STATE'), ('Rewind step', 'M + L2', 'REWIND'),
           ('Previous slot', 'M + Left', 'STATE_SLOT_MINUS'),
           ('Next slot', 'M + Right', 'STATE_SLOT_PLUS'), ('Quit game', 'M + Start', 'QUIT')]


def button_rect(index):
    return (32 + index % 3 * 326, 216 + index // 3 * 158, 308, 140)


def contains(rect, x, y):
    left, top, width, height = rect
    return left <= x < left + width and top <= y < top + height


def hit(x, y, keyboard_layout=None):
    if keyboard_layout is not None:
        if contains(KEYBOARD_BACK, x, y):
            return 'controls'
        return next((code for _, code, rect in keyboard_layout if contains(rect, x, y)), None)
    if contains(KEYBOARD_TAB, x, y):
        return 'keyboard'
    for index in range(len(BUTTONS)):
        left, top, width, height = button_rect(index)
        if left <= x < left + width and top <= y < top + height:
            return index
    return None


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


class Status:
    def __init__(self, pid):
        self.pid = pid
        self.values = {}
        self.fps = None
        self.keyboard = False
        self.commands = queue.Queue()
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def query(self, sock, key):
        prefix = 'GET_CONFIG_PARAM ' + key + ' '
        sock.sendto((prefix.rstrip() + '\n').encode(), ('127.0.0.1', 55355))
        deadline = time.monotonic() + .15
        while time.monotonic() < deadline:
            try:
                reply = sock.recv(8192).decode(errors='replace').strip()
                if reply.startswith(prefix):
                    value = reply[len(prefix):]
                    return None if value == 'unsupported' else value
            except socket.timeout:
                break
        return None

    def run(self):
        previous = None
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(.05)
            while not self.stop.is_set() and alive(self.pid):
                while True:
                    try:
                        action, slot = self.commands.get_nowait()
                    except queue.Empty:
                        break
                    if action in ('SAVE_STATE', 'LOAD_STATE'):
                        action = ('SAVE_STATE_SLOT ' if action == 'SAVE_STATE' else 'LOAD_STATE_SLOT ') + str(slot)
                    elif action == 'FAST_FORWARD':
                        enabled = self.query(sock, 'fast_forward') == 'true'
                        action = 'SET_OPTION fast_forward ' + ('off' if enabled else 'on')
                    sock.sendto((action + '\n').encode(), ('127.0.0.1', 55355))
                    if action == 'QUIT' and not self.stop.wait(.15) and alive(self.pid):
                        sock.sendto(b'QUIT\n', ('127.0.0.1', 55355))
                keys = ['game_focus'] if self.keyboard else ['frame_count', 'state_slot', 'fast_forward', 'fps', 'game_focus']
                if not self.keyboard:
                    keys += [key for key in ('content', 'savestate_directory') if key not in self.values]
                update = dict(self.values)
                for key in keys:
                    value = self.query(sock, key)
                    if value is not None:
                        update[key] = value
                now = time.monotonic()
                if self.keyboard:
                    previous = None
                else:
                    try:
                        frames = int(update.get('frame_count', ''))
                        if previous and frames >= previous[0]:
                            self.fps = (frames - previous[0]) / (now - previous[1])
                        previous = (frames, now)
                    except ValueError:
                        pass
                self.values = update
                self.stop.wait(.5)


class Panel:
    def __init__(self, pid, rom, keyboard_default=False, core=""):
        self.pid, self.rom = pid, rom
        self.status = Status(pid)
        self.pending = None
        self.message = 'Load, replace and quit require a second tap.'
        self.pressed = None
        self.keyboard_profile = keyboard_profile(core)
        self.keyboard_layout = tuple(keys(self.keyboard_profile))
        self.modifier_keys = modifiers(self.keyboard_profile)
        self.keyboard_mode = False
        self.keyboard_device = None
        self.keyboard_modifiers = set()
        self.restore_focus = False
        self.running = True
        self.cache = {}
        self.thumbnail = None
        self.thumbnail_shape = (208, 156)
        self.thumbnail_key = None
        self.next_preview = 0
        self.preview_label = 'No state in this slot'
        self.state_path = None
        self.save_requested = None
        os.environ['SDL_VIDEO_WAYLAND_WMCLASS'] = 'lowerdeck'
        os.environ['SDL_APP_ID'] = 'lowerdeck'
        sdl.SetHint(sdl.HINT_VIDEO_WAYLAND_WMCLASS, b'lowerdeck')
        sdl.SetHint(b'SDL_TOUCH_MOUSE_EVENTS', b'1')
        sdl.SetHint(b'SDL_MOUSE_TOUCH_EVENTS', b'0')
        if sdl.Init(sdl.INIT_VIDEO | sdl.INIT_EVENTS) != 0:
            raise RuntimeError(sdl.error())
        sdl._sdl.SDL_ShowCursor(0)
        sdl.TTF_Init()
        sdl.IMG_Init(sdl.IMG_INIT_PNG)
        self.window = sdl.CreateWindow(b'ButterflyOS Game Controls', sdl.WINDOWPOS_UNDEFINED,
                                      sdl.WINDOWPOS_UNDEFINED, WIDTH, HEIGHT,
                                      sdl.WINDOW_FULLSCREEN_DESKTOP | sdl.WINDOW_BORDERLESS)
        self.renderer = sdl.CreateRenderer(self.window, -1, 1)
        if not self.renderer:
            raise RuntimeError(sdl.error())
        logical = sdl._sdl.SDL_RenderSetLogicalSize
        logical.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        logical(self.renderer, WIDTH, HEIGHT)
        fonts = list(Path('/usr/share/fonts').rglob('DejaVuSansCondensed.ttf'))
        fonts += list(Path('/usr/share/fonts').rglob('LiberationSans-Regular.ttf'))
        fonts += list(Path('/usr/share/fonts').rglob('NotoSansCJKsc-Regular.otf'))
        if not fonts:
            raise RuntimeError('No panel font available')
        self.fonts = {size: sdl.TTF_OpenFont(str(fonts[0]).encode(), size) for size in (21, 27, 32)}
        if keyboard_default:
            self.open_keyboard()

    def fill(self, rect, color):
        sdl.SetRenderDrawColor(self.renderer, *color)
        sdl.RenderFillRect(self.renderer, ctypes.byref(sdl.Rect(*rect)))

    def text(self, value, x, y, size=27, color=TEXT, center=None):
        key = (value, size, color)
        if key not in self.cache:
            if len(self.cache) > 96:
                for texture, _, _ in self.cache.values():
                    sdl.DestroyTexture(texture)
                self.cache.clear()
            surface = sdl.TTF_RenderUTF8_Blended(self.fonts[size], value.encode(), sdl.Color(*color))
            if not surface:
                return
            self.cache[key] = (sdl.CreateTextureFromSurface(self.renderer, surface),
                               surface.contents.w, surface.contents.h)
            sdl.FreeSurface(surface)
        texture, width, height = self.cache[key]
        if center is not None:
            x = center - width // 2
        sdl.RenderCopy(self.renderer, texture, None, ctypes.byref(sdl.Rect(x, y, width, height)))

    def slot(self):
        try:
            return int(self.status.values.get('state_slot', '0'))
        except ValueError:
            return 0

    def preview(self):
        if time.monotonic() < self.next_preview:
            return
        self.next_preview = time.monotonic() + 1
        content = self.status.values.get('content')
        directory = self.status.values.get('savestate_directory')
        self.state_path = None
        if content and directory:
            base = Path(directory) / (Path(content).name + '.state')
            slot = self.slot()
            self.state_path = Path(str(base) + ('.auto' if slot < 0 else str(slot) if slot else ''))
        state = self.state_path
        key = None
        self.preview_label = 'No state in this slot'
        if state and state.is_file():
            changed = state.stat().st_mtime
            self.preview_label = time.strftime('Saved %b %d, %H:%M', time.localtime(changed))
            key = (str(state) + '.png', changed)
            if self.save_requested and changed > self.save_requested[1]:
                self.message = 'Saved slot ' + str(self.save_requested[0])
                self.save_requested = None
        if key != self.thumbnail_key:
            if self.thumbnail:
                sdl.DestroyTexture(self.thumbnail)
            self.thumbnail = None
            if key and Path(key[0]).is_file():
                surface = sdl.IMG_Load(key[0].encode())
                if surface:
                    self.thumbnail = sdl.CreateTextureFromSurface(self.renderer, surface)
                    self.thumbnail_shape = (surface.contents.w, surface.contents.h)
                    sdl.FreeSurface(surface)
            self.thumbnail_key = key

    def activate(self, index):
        action = BUTTONS[index][2]
        slot = self.slot()
        now = time.monotonic()
        confirm = action in ('LOAD_STATE', 'QUIT') or (action == 'SAVE_STATE' and self.state_path and self.state_path.exists())
        identity = (action, slot)
        if confirm and not (self.pending and self.pending[0] == identity and now < self.pending[1]):
            if action == 'LOAD_STATE' and not (self.state_path and self.state_path.exists()):
                self.message = 'No save state in slot ' + str(slot)
                return
            self.pending = (identity, now + 4)
            self.message = ('Quit game' if action == 'QUIT' else
                            ('Replace' if action == 'SAVE_STATE' else 'Load') + ' slot ' + str(slot)) + '? Tap again to confirm.'
        else:
            self.pending = None
            if action == 'SAVE_STATE':
                self.save_requested = (slot, self.state_path.stat().st_mtime if self.state_path and self.state_path.exists() else 0)
            self.status.commands.put((action, slot))
            self.message = BUTTONS[index][0] + ' requested'

    def focus_game(self):
        return subprocess.run(['swaymsg', '[pid=' + str(self.pid) + ']', 'focus'],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0

    def open_keyboard(self):
        self.keyboard_mode = self.status.keyboard = True
        self.pending = None
        self.message = 'Preparing keyboard input…'

    def close_keyboard(self):
        self.keyboard_mode = self.status.keyboard = False
        self.keyboard_modifiers.clear()
        if self.restore_focus:
            self.status.commands.put(('SET_OPTION game_focus off', 0))
            self.restore_focus = False
        self.message = 'Load, replace and quit require a second tap.'

    def keyboard_key(self, code):
        if code in self.modifier_keys:
            self.keyboard_modifiers.symmetric_difference_update({code})
            return
        game_focus = self.status.values.get('game_focus')
        if game_focus != 'true':
            if game_focus == 'false':
                self.status.commands.put(('SET_OPTION game_focus on', 0))
                self.restore_focus = True
                self.message = 'Enabling keyboard input. Tap the key again.'
            else:
                self.message = 'Waiting for RetroArch keyboard input.'
            return
        try:
            if not self.focus_game() or not alive(self.pid):
                self.message = 'The game window is unavailable.'
                return
            if self.keyboard_device is None:
                self.keyboard_device = VirtualKeyboard(self.keyboard_layout)
            self.keyboard_device.press(code, self.keyboard_modifiers)
            self.message = 'Modifier keys apply to the next key.'
        except OSError:
            self.message = 'The touch keyboard is unavailable.'
        finally:
            self.keyboard_modifiers.clear()

    def draw_keyboard(self):
        self.fill((0, 0, WIDTH, HEIGHT), BG)
        self.text('Keyboard', 32, 28, 32)
        self.fill(KEYBOARD_BACK, PANEL)
        self.text('Game controls', 0, 32, 21, center=897)
        self.text(self.message, 0, 34, 21, MUTED, center=512)
        for label, code, rect in self.keyboard_layout:
            left, top, width, height = rect
            active = code in self.keyboard_modifiers or code == self.pressed
            self.fill(rect, ACCENT if active else PANEL)
            label = SHIFT_LABELS.get(label, label) if 42 in self.keyboard_modifiers and self.keyboard_profile not in ('fuse', 'vice', 'plus4') else label
            self.text(label, 0, top + (height - 21) // 2, 21, BG if active else TEXT,
                      center=left + width // 2)
        sdl.RenderPresent(self.renderer)

    def draw(self):
        if self.keyboard_mode:
            self.draw_keyboard()
            return
        self.fill((0, 0, WIDTH, HEIGHT), BG)
        name = Path(self.status.values.get('content') or self.rom).name
        width, height = ctypes.c_int(), ctypes.c_int()
        original = name
        while name:
            sdl.TTF_SizeUTF8(self.fonts[32], name.encode(), ctypes.byref(width), ctypes.byref(height))
            if width.value <= 710:
                break
            original = original[:-1]
            name = original + '...'
        self.text(name, 32, 20, 32)
        fps = self.status.fps
        self.text('Display FPS: ' + ('--' if fps is None else f'{fps:.1f}'), 32, 75, 27, ACCENT)
        enabled = self.status.values.get('fast_forward') == 'true'
        self.text('Fast-forward: ' + ('ON' if enabled else 'OFF'), 340, 75, 27)
        self.text('State slot ' + str(self.slot()), 32, 120, 27)
        self.text(self.preview_label, 32, 160, 21, MUTED)
        self.fill((772, 18, 220, 176), PANEL)
        if self.thumbnail:
            width, height = self.thumbnail_shape
            scale = min(208 / width, 156 / height)
            width, height = round(width * scale), round(height * scale)
            rect = sdl.Rect(882 - width // 2, 102 - height // 2, width, height)
            sdl.RenderCopy(self.renderer, self.thumbnail, None, ctypes.byref(rect))
        else:
            self.text('State preview', 0, 80, 21, MUTED, center=882)
        for index, (label, hint, action) in enumerate(BUTTONS):
            left, top, width, height = button_rect(index)
            active = ((action == 'FAST_FORWARD' and enabled) or
                      (action == 'FPS_TOGGLE' and self.status.values.get('fps') == 'true'))
            self.fill((left, top, width, height), ACCENT if active else (67, 102, 144, 255))
            self.fill((left + 2, top + 2, width - 4, height - 4), (25, 74, 106, 255) if index == self.pressed else PANEL)
            self.text(label, 0, top + 32, 27, TEXT, center=left + width // 2)
            self.text(hint, 0, top + 80, 21, MUTED, center=left + width // 2)
        self.text(self.message[:65], 32, 711, 21, MUTED)
        self.fill(KEYBOARD_TAB, PANEL)
        self.text('Keyboard', 0, 711, 21, center=725)
        sdl.RenderPresent(self.renderer)

    def run(self):
        event = sdl.Event()
        last = None
        try:
            while self.running and alive(self.pid):
                while sdl.PollEvent(ctypes.byref(event)):
                    if event.type == sdl.EVENT_QUIT:
                        self.running = False
                    elif event.type in (sdl.EVENT_MOUSEBUTTONDOWN, sdl.EVENT_MOUSEBUTTONUP):
                        mouse = ctypes.cast(ctypes.byref(event), ctypes.POINTER(sdl.MouseButtonEvent)).contents
                        if mouse.button != 1:
                            continue
                        index = hit(mouse.x, mouse.y, self.keyboard_layout if self.keyboard_mode else None)
                        if event.type == sdl.EVENT_MOUSEBUTTONDOWN:
                            self.pressed = index
                        else:
                            if index is not None and index == self.pressed:
                                if index == 'controls':
                                    self.close_keyboard()
                                elif index == 'keyboard':
                                    self.open_keyboard()
                                elif self.keyboard_mode:
                                    self.keyboard_key(index)
                                else:
                                    self.activate(index)
                            self.pressed = None
                            if not self.keyboard_mode:
                                self.focus_game()
                if not self.keyboard_mode:
                    try:
                        self.preview()
                    except OSError:
                        self.next_preview = time.monotonic() + 1
                elif self.message == 'Preparing keyboard input…' and self.status.values.get('game_focus') is not None:
                    if self.status.values['game_focus'] == 'false':
                        self.status.commands.put(('SET_OPTION game_focus on', 0))
                        self.restore_focus = True
                    self.message = 'Modifier keys apply to the next key.'
                state = (repr(self.status.values), None if self.status.fps is None else round(self.status.fps, 1),
                         self.pressed, self.message, self.thumbnail_key, self.keyboard_mode, tuple(sorted(self.keyboard_modifiers)))
                if state != last:
                    self.draw()
                    if last is None:
                        self.focus_game()
                    last = state
                time.sleep(.02)
        finally:
            if self.keyboard_device:
                self.keyboard_device.close()
            if self.restore_focus and alive(self.pid):
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                    sock.sendto(b'SET_OPTION game_focus off\n', ('127.0.0.1', 55355))
            self.status.stop.set()
            self.status.thread.join(timeout=2)
            for texture, _, _ in self.cache.values():
                sdl.DestroyTexture(texture)
            if self.thumbnail:
                sdl.DestroyTexture(self.thumbnail)
            for font in self.fonts.values():
                sdl.TTF_CloseFont(font)
            sdl.DestroyRenderer(self.renderer)
            sdl.DestroyWindow(self.window)
            sdl.TTF_Quit()
            sdl.IMG_Quit()
            sdl.Quit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ra-pid', type=int, required=True)
    parser.add_argument('--rom', default='Game controls')
    parser.add_argument('--core', default='')
    parser.add_argument('--platform', default='')
    args = parser.parse_args()
    if args.platform == 'nds' or args.ra_pid <= 0 or not alive(args.ra_pid):
        return
    panel = Panel(args.ra_pid, args.rom, computer_keyboard(args.platform, args.core), args.core)
    signal.signal(signal.SIGTERM, lambda *_: setattr(panel, 'running', False))
    signal.signal(signal.SIGINT, lambda *_: setattr(panel, 'running', False))
    panel.run()


if __name__ == '__main__':
    main()
