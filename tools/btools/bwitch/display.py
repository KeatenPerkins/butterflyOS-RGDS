#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Bwitch dual-screen SDL surfaces, adapted from ButterflyOS Btube."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import ctypes as C

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def _load(name, path):
    """Load a module from an exact file path without touching sys.path.

    /usr/share/lowerdeck has its own layout.py and main.py; blindly adding
    that directory to sys.path would shadow this app's same-named modules.
    """
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sdl = _load('lowerdeck_sdl2', '/usr/share/lowerdeck/sdl2.py')  # noqa: E402

from collections import namedtuple
Rect = namedtuple('Rect', 'x y w h')
SW, SH = 1024, 768
TOP, BOTTOM = 'ButterflyOS Bwitch', 'ButterflyOS Bwitch Bottom'
BACKGROUND = (8, 19, 38, 255)
BUTTON = (26, 49, 77, 255)
SELECTED = (32, 116, 138, 255)
ACCENT = (16, 217, 255, 255)
TEXT = (217, 231, 255, 255)
MUTED = (185, 196, 214, 255)


def sway(*args):
    result = subprocess.run(['swaymsg', '-r', *args], capture_output=True, text=True, timeout=3)
    if not result.stdout:
        raise RuntimeError(result.stderr.strip() or 'Sway IPC is unavailable')
    return json.loads(result.stdout)


def _outputs():
    state = Path('/storage/.config/sway/butterflyos-touch')
    names = [(state / output).read_text().strip() for output in ('primary', 'secondary')]
    if not all(name and all(c.isascii() and (c.isalnum() or c in '-_') for c in name) for name in names) \
            or names[0] == names[1]:
        raise RuntimeError('Two active RG DS Plus displays are required')
    return names  # (primary, secondary)


def _find_windows(titles, pids, deadline):
    def windows(node):
        if node.get('pid') in pids and node.get('name') in titles:
            yield node['name'], node['id']
        for child in node.get('nodes', []) + node.get('floating_nodes', []):
            yield from windows(child)

    while True:
        ids = dict(windows(sway('-t', 'get_tree')))
        if all(title in ids for title in titles):
            return ids
        if time.monotonic() >= deadline:
            raise RuntimeError('Could not find window(s): ' + ', '.join(titles))
        time.sleep(.04)


def place_bottom():
    """Place this process's own window on the secondary (touch) display."""
    _, secondary = _outputs()
    ids = _find_windows((BOTTOM,), {os.getpid()}, time.monotonic() + 4)
    result = sway(f'[con_id={ids[BOTTOM]}]', 'floating enable,',
                  'move container to output', secondary + ',', 'fullscreen enable,', 'focus')
    if not result or not all(item.get('success') for item in result):
        raise RuntimeError('Could not place the Bwitch controls')


def place_top(mpv_pid, title=TOP, timeout=6):
    """Place mpv's own window on the primary (video) display."""
    primary, _ = _outputs()
    ids = _find_windows((title,), {mpv_pid}, time.monotonic() + timeout)
    result = sway(f'[con_id={ids[title]}]', 'floating enable,',
                  'move container to output', primary + ',', 'fullscreen enable')
    if not result or not all(item.get('success') for item in result):
        raise RuntimeError('Could not place Bwitch video')


def bind(name, returns, *args):
    function = getattr(sdl._sdl, name)
    function.restype, function.argtypes = returns, args
    return function


class Screen:
    """Thin SDL window/renderer wrapper, shared by both displays."""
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
        self.labels = {}
        fonts = (list(Path('/usr/share/fonts').rglob('DejaVuSansCondensed.ttf')) or
                 list(Path('/usr/share/fonts').rglob('DejaVuSans.ttf')) or
                 list(Path('/usr/share/fonts').rglob('LiberationSans-Regular.ttf')))
        self.font = sdl.TTF_OpenFont(os.fsencode(fonts[0]), 26) if fonts else None
        self.small_font = sdl.TTF_OpenFont(os.fsencode(fonts[0]), 20) if fonts else None
        if not self.font:
            raise RuntimeError('Bwitch needs a system font')

    def box(self, rect, color):
        sdl.SetRenderDrawColor(self.renderer, *color)
        sdl.RenderFillRect(self.renderer, C.byref(sdl.Rect(rect.x, rect.y, rect.w, rect.h)))

    def text(self, text, x, y, color=TEXT, small=False, cache_key=None, center=0):
        font = self.small_font if small and self.small_font else self.font
        key = cache_key if cache_key is not None else (text, small, color)
        if key not in self.labels:
            surface = sdl.TTF_RenderUTF8_Blended(font, text.encode('utf-8', 'replace'), sdl.Color(*color))
            if not surface:
                return
            texture = sdl.CreateTextureFromSurface(self.renderer, surface)
            width, height = surface.contents.w, surface.contents.h
            sdl.FreeSurface(surface)
            if not texture:
                return
            if len(self.labels) >= 96:
                obsolete, _, _ = self.labels.pop(next(iter(self.labels)))
                sdl.DestroyTexture(obsolete)
            self.labels[key] = texture, width, height
        texture, width, height = self.labels[key]
        if center:
            x += (center - width) // 2
        sdl.RenderCopy(self.renderer, texture, None, C.byref(sdl.Rect(x, y, width, height)))

    def close(self):
        for texture, _, _ in self.labels.values():
            sdl.DestroyTexture(texture)
        if self.font:
            sdl.TTF_CloseFont(self.font)
        if self.small_font:
            sdl.TTF_CloseFont(self.small_font)
        sdl.DestroyRenderer(self.renderer)
        sdl.DestroyWindow(self.window)
