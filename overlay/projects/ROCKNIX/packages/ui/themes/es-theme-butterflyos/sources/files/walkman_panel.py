#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-only
"""Render the lower cassette player and send touch commands to mpv."""
import ctypes as C
import json
import os
from pathlib import Path
import signal
import socket
import sys
import time

from main import ACCENT, BG, MUTED, Screen, bind, sdl

# The artwork is drawn in Screen's 1024x768 logical coordinate space.
BUTTONS = ((80, 289), (304, 506), (521, 724), (741, 946))
COMMANDS = (['playlist-prev', 'weak'], ['cycle', 'pause'], ['playlist-next', 'weak'])


def ipc(address, command, timeout=.2):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.settimeout(timeout)
        client.connect(address)
        client.sendall(json.dumps({'command': command, 'request_id': 1}).encode() + b'\n')
        with client.makefile('rb') as messages:
            for line in messages:
                result = json.loads(line)
                if result.get('request_id') == 1:
                    return result.get('data') if result.get('error') == 'success' else None


def repeat_mode(address):
    if ipc(address, ['get_property', 'loop-file']) == 'inf':
        return 'One'
    if ipc(address, ['get_property', 'loop-playlist']) == 'inf':
        return 'All'
    return 'Off'


class PlayerEvents:
    """Follow mpv's IPC lifetime so its lower window can close promptly."""
    def __init__(self, address):
        self.address = address
        self.connection = None
        self.pending = b''

    def ended(self):
        if self.connection is None:
            connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            connection.setblocking(False)
            try:
                connection.connect(self.address)
            except OSError:
                connection.close()
                return False
            self.connection = connection
        try:
            chunk = self.connection.recv(8192)
        except BlockingIOError:
            return False
        except OSError:
            return True
        if not chunk:
            return True
        lines = (self.pending + chunk).split(b'\n')
        self.pending = lines.pop()
        return any(json.loads(line).get('event') == 'shutdown' for line in lines if line)

    def close(self):
        if self.connection is not None:
            self.connection.close()


def touch(address, x, y):
    if not 545 <= y < 703:
        return
    index = next((i for i, (left, right) in enumerate(BUTTONS) if left <= x < right), None)
    if index is None:
        return
    if index < len(COMMANDS):
        ipc(address, COMMANDS[index])
        return
    mode = repeat_mode(address)
    ipc(address, ['set_property', 'loop-file', 'inf' if mode == 'All' else 'no'])
    ipc(address, ['set_property', 'loop-playlist', 'inf' if mode == 'Off' else 'no'])


def main(address):
    os.environ['SDL_VIDEO_WAYLAND_WMCLASS'] = 'butterflyos-walkman'
    sdl.SetHint(sdl.HINT_VIDEO_WAYLAND_WMCLASS, b'butterflyos-walkman')
    sdl.SetHint(b'SDL_TOUCH_MOUSE_EVENTS', b'1')
    if sdl.Init(sdl.INIT_VIDEO | sdl.INIT_EVENTS):
        raise RuntimeError(sdl.error())
    sdl.TTF_Init()
    sdl._sdl.SDL_ShowCursor(0)
    screen = Screen('ButterflyOS Files Bottom')
    load = C.CDLL('libSDL2_image-2.0.so.0').IMG_Load
    load.argtypes = [C.c_char_p]
    load.restype = C.POINTER(sdl.Surface)
    surface = load(os.fsencode(Path(__file__).with_name('walkman-controls.png')))
    if not surface:
        raise RuntimeError(sdl.error())
    texture = sdl.CreateTextureFromSurface(screen.renderer, surface)
    sdl.FreeSurface(surface)
    if not texture:
        raise RuntimeError(sdl.error())
    window_id = bind('SDL_GetWindowID', C.c_uint32, C.c_void_p)(screen.window)
    event = sdl.Event()
    running = True

    def stop(*_):
        nonlocal running
        running = False

    signal.signal(signal.SIGTERM, stop)
    last = None
    next_update = 0
    player_events = PlayerEvents(address)
    try:
        while running and not player_events.ended():
            while sdl.PollEvent(C.byref(event)):
                if event.type == sdl.EVENT_QUIT:
                    stop()
                elif event.type == 0x402:  # Release activates the visible button once.
                    mouse = C.cast(C.byref(event), C.POINTER(sdl.MouseButtonEvent)).contents
                    if mouse.windowID == window_id and mouse.button == 1:
                        try:
                            touch(address, mouse.x, mouse.y)
                        except (OSError, ValueError):
                            pass
                        next_update = 0
                elif event.type == 0x200:
                    last = None
            now = time.monotonic()
            if now >= next_update:
                try:
                    state = ('Paused' if ipc(address, ['get_property', 'pause']) else 'Playing',
                             repeat_mode(address))
                except (OSError, ValueError):
                    state = ('Connecting…', 'Off')
                if state != last:
                    sdl.RenderCopy(screen.renderer, texture, None, None)
                    screen.box((310, 83, 450, 55), BG)
                    screen.text(f'{state[0]}  ·  Repeat {state[1]}', 330, 93, 28,
                                ACCENT if state[0] == 'Playing' else MUTED, 410)
                    screen.present()
                    last = state
                next_update = now + .4
            time.sleep(.02)
    finally:
        player_events.close()
        sdl.DestroyTexture(texture)
        screen.close()
        sdl.TTF_Quit()
        sdl.Quit()


if __name__ == '__main__':
    main(sys.argv[1])
