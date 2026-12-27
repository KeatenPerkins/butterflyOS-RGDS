#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Bwitch for ButterflyOS RG DS Plus."""
import ctypes as C
import os
from pathlib import Path
from urllib.parse import urlsplit
import queue
import signal
import subprocess
import threading
import time

from account import Account, AccountError, HOME, read, store
from display import (sdl, bind, Screen, Rect, TOP, BOTTOM, BACKGROUND, BUTTON, TEXT,
                     MUTED, ACCENT, place_top, place_bottom)
from playback import Playback
from stream import HEIGHTS, channel

PURPLE = (104, 66, 202, 255)
BAND = (16, 32, 56, 255)
GREEN = (90, 235, 174, 255)
PREFS = HOME / 'preferences.json'


class Bwitch:
    def __init__(self, bottom):
        self.bottom = bottom
        self.top = self.playback = None
        self.running = self.dirty = True
        self.events = queue.Queue()
        self.task = None
        self.buttons = []
        self.focus = 1
        self.page = 0
        self.tab = 'Channel'
        self.status = 'Type a channel name to watch, or sign in for your live channels.'
        self.name = ''
        self.rows = []
        self.code = self.matrix = None
        self.account = Account(Path(__file__).with_name('client-id.txt').read_text().strip())
        prefs = read(PREFS)
        self.limit = prefs.get('limit', 480)
        if self.limit not in HEIGHTS:
            self.limit = 480
        self.favorites = prefs.get('favorites', [])
        self.last = prefs.get('last', '')
        self.last_poll = self.retry_validation = 0
        self.paused = self.muted = False
        self.pad = None
        self.menu_held = False

    def save(self):
        store(PREFS, dict(limit=self.limit, favorites=self.favorites, last=self.last))

    def job(self, action, fn):
        self.cancel()
        event = self.task = threading.Event()

        def worker():
            try:
                value = fn(event)
                self.events.put((event, (action, value)))
            except AccountError as e:
                self.events.put((event, ('error', str(e))))
            except Exception:
                self.events.put((event, ('error', 'Could not reach Twitch. Check Wi-Fi and try again.')))
        threading.Thread(target=worker, daemon=True).start()

    def cancel(self):
        if self.task:
            self.task.set()
            self.task = None
        self.code = self.matrix = None

    def browse(self, tab):
        self.cancel()
        self.focus = 1
        self.page = 0
        self.tab = tab
        self.status = ''
        self.rows = []
        if tab == 'Saved':
            self.rows = [(n, '') for n in self.favorites]
            if not self.rows:
                self.status = 'Tap Save channel during playback to add a favorite.'
        elif tab == 'Following':
            if self.account.tokens:
                self.status = 'Checking live channels…'
                self.job('results', lambda _: self.account.channels())
            else:
                self.tab = 'Account'
                self.status = 'Sign in to see who is live.'
        elif tab == 'Channel':
            self.status = 'Enter a channel name. Watch works without signing in.'

    def login(self):
        self.status = 'Requesting a code from Twitch…'
        self.job('device', lambda _: self.account.device())

    def logout(self):
        self.cancel()
        self.account.logout()
        self.rows = []
        self.status = 'Signed out on this device.'

    def result(self, action, data):
        self.task = None
        self.focus = 1
        if action == 'error':
            if data == 'Please sign in again.':
                self.account.logout()
                self.tab = 'Account'
            self.cancel()
            self.status = data
        elif action == 'device':
            import qrcode
            qr = qrcode.QRCode(box_size=1, border=4)
            uri = data['verification_uri']
            parsed = urlsplit(uri)
            if parsed.scheme != 'https' or parsed.netloc not in ('www.twitch.tv', 'twitch.tv') or parsed.path != '/activate':
                self.status = 'Twitch returned an unexpected activation page.'
                return
            qr.add_data(uri)
            self.job('login', lambda cancel: self.account.poll(data, cancel))
            self.code, self.matrix = data['user_code'], qr.get_matrix()
            self.status = 'Waiting for approval on Twitch…'
        elif action == 'login':
            self.account.save(data)
            self.browse('Following')
        elif action == 'results':
            self.rows = data
            self.status = 'No live channels found.' if not data else f'{len(data)} live channels'
        elif action == 'validate' and not self.playback:
            self.status = 'Signed in. Open Following to see live channels.'

    def search(self):
        if not self.account.tokens:
            self.browse('Account')
            self.status = 'Sign in for search, or use Watch with an exact channel name.'
            return
        query = channel(self.name)
        self.browse('Results')
        self.status = 'Looking for live channels…'
        self.job('results', lambda _: self.account.channels(query))

    def toggle_saved(self):
        if self.last in self.favorites:
            self.favorites.remove(self.last)
        else:
            self.favorites.insert(0, self.last)
        self.save()

    def play(self, value):
        name = channel(value)
        self.cancel()
        self.stop()
        self.last = self.name = name
        self.save()
        self.focus = 1
        self.status = 'Connecting to Twitch…'
        self.quality = ''
        self.paused = self.muted = self.placed = False
        self.started = self.progress = time.monotonic()
        self.position = None
        self.playback = Playback(name, self.limit, self.events)
        if self.top:
            self.top.close()
            self.top = None
        self.dirty = True

    def stop(self, message=''):
        if self.playback:
            self.playback.close()
            self.playback = None
            self.browse('Channel')
            self.status = message
            self.dirty = True

    def quality_limit(self, limit):
        if self.limit != limit:
            self.limit = limit
            self.save()
            if self.playback:
                self.play(self.last)

    def toggle(self, key):
        attr = 'paused' if key == 'pause' else 'muted'
        value = not getattr(self, attr)
        self.playback.command('set_property', key, value)
        setattr(self, attr, value)

    def tick(self):
        while not self.events.empty():
            source, value = self.events.get_nowait()
            if source is self.task and source is not None:
                self.result(*value)
            elif source is self.playback:
                if value.startswith('selected '):
                    self.quality = value.split()[1]
                    self.status = 'Buffering ' + self.quality + '…'
                elif value == 'break':
                    self.status = 'Ad break  •  Waiting for the live stream…'
                elif value == 'offline':
                    self.stop('Channel offline or unavailable. Check the name and try again.')
                elif value == 'quality':
                    self.stop('No stream at this quality or lower. Try a higher limit.')
                else:
                    self.stop('Stream unavailable. Check your connection or try another channel.')
            self.dirty = True
        now = time.monotonic()
        if self.account.tokens and not self.task and now >= max(self.account.valid_until, self.retry_validation):
            self.retry_validation = now + 60
            self.job('validate', lambda _: self.account.validate())
        p = self.playback
        if not p or now < self.last_poll + .6:
            return
        self.last_poll = now
        if p.player.poll() is not None:
            self.stop('Playback ended. Tap Watch to retry.')
            return
        if not self.placed:
            try:
                place_top(p.player.pid, 'ButterflyOS Bwitch Video', timeout=.15)
                place_bottom()
                self.placed = True
            except (RuntimeError, subprocess.SubprocessError):
                if now - self.started > 12:
                    self.stop('Could not place the video on the top screen.')
                return
        try:
            position = p.command('get_property', 'time-pos')
            if position is not None and position != self.position:
                self.position, self.progress = position, now
                if self.status != 'Live':
                    self.status, self.dirty = 'Live', True
            elif self.paused:
                self.progress = now
            elif now - self.progress > 155:
                self.stop('Stream timed out. Tap Watch to retry.')
            elif now - self.progress > 10 and self.status == 'Live':
                self.status, self.dirty = 'Buffering…', True
        except (OSError, ValueError):
            pass

    def back(self):
        if self.playback:
            self.stop()
        elif self.tab != 'Channel':
            self.browse('Channel')
        elif self.name:
            self.name = ''
        else:
            self.running = False

    def button(self, x, y, w, h, label, action, active=False):
        rect = Rect(x, y, w, h)
        if self.pad and self.focus == len(self.buttons):
            self.bottom.box(Rect(x-2, y-2, w+4, h+4), ACCENT)
        self.bottom.box(rect, PURPLE if active else BUTTON)
        self.bottom.text(label, x, y+(h-30)//2, center=w)
        self.buttons.append((rect, action))

    def draw(self):
        b = self.bottom
        self.buttons = []
        place_windows = not self.playback and not self.top
        b.box(Rect(0, 0, 1024, 768), BACKGROUND)
        b.box(Rect(0, 0, 1024, 82), BAND)
        b.box(Rect(26, 23, 8, 36), ACCENT)
        b.text('Bwitch', 50, 24)
        b.text('TWITCH   /   LIVE', 179, 29, MUTED, True)
        self.button(861, 12, 140, 58, 'Exit', self.quit)
        if self.playback:
            b.text(self.last, 35, 122, TEXT)
            b.text(self.quality or 'Connecting', 705, 122, GREEN)
            self.button(28, 209, 314, 120, 'Resume' if self.paused else 'Pause', lambda: self.toggle('pause'))
            self.button(355, 209, 314, 120, 'Unmute' if self.muted else 'Mute', lambda: self.toggle('mute'))
            self.button(682, 209, 314, 120, 'Stop', self.stop)
            self.button(28, 350, 968, 82, 'Remove favorite' if self.last in self.favorites else 'Save channel', self.toggle_saved)
            b.text('Maximum quality  •  Changing this reconnects the stream', 30, 489, MUTED, True)
        else:
            if not self.top:
                self.top = Screen(TOP)
            self.paint_top()
            for i, key in enumerate(('Channel', 'Saved', 'Following', 'Account')):
                self.button(24 + i*246, 96, 236, 68, key, lambda k=key: self.browse(k), self.tab == key)
            if self.tab == 'Channel':
                b.box(Rect(25, 181, 620, 66), BAND)
                b.text(self.name or 'Channel name', 40, 198, TEXT if self.name else MUTED)
                self.button(657, 181, 162, 66, 'Search', self.search)
                self.button(830, 181, 168, 66, 'Watch', lambda: self.play(self.name), True)
                for i, row in enumerate(('1234567890','qwertyuiop','asdfghjkl_', 'zxcvbnm')):
                    for j, key in enumerate(row):
                        self.button(25 + j*98, 264+i*74, 90, 66, key.upper(), lambda c=key: self.type_key(c))
                self.button(711, 486, 137, 66, 'Delete', lambda: self.type_key('del'))
                self.button(857, 486, 139, 66, 'Clear', lambda: self.type_key('clear'))
            elif self.tab == 'Account':
                if self.code:
                    b.text('Scan the code on the top screen with your phone.', 46, 223)
                    b.text('Or visit twitch.tv/activate and enter', 46, 288)
                    b.text(self.code, 46, 350, GREEN)
                    self.button(40, 461, 300, 78, 'Cancel', lambda: self.browse('Channel'))
                elif self.account.tokens:
                    b.text('Your Twitch account is linked on this device.', 40, 250)
                    self.button(40, 381, 358, 80, 'Sign out', self.logout)
                else:
                    b.text('Use your phone to link Twitch and see followed streams.', 40, 235)
                    b.text('Public streams work without a login.', 40, 295, MUTED)
                    self.button(40, 385, 358, 80, 'Sign in with Twitch', self.login, True)
            else:
                for i, (name, game) in enumerate(self.rows[self.page*4:self.page*4+4]):
                    self.button(27, 177+i*81, 970, 72, name, lambda n=name: self.play(n))
                if self.page:
                    self.button(27, 508, 212, 58, 'Previous', lambda: self.turn(-1))
                if (self.page+1)*4 < len(self.rows):
                    self.button(787, 508, 210, 58, 'Next', lambda: self.turn(1))
        for i, height in enumerate(HEIGHTS):
            self.button(25+i*246, 587, 236, 80, f'{height}p', lambda h=height: self.quality_limit(h), height==self.limit)
        b.text('Paused' if self.playback and self.paused else self.status, 28, 703, ACCENT, True)
        sdl.RenderPresent(b.renderer)
        if place_windows:
            place_top(os.getpid())
            place_bottom()

    def paint_top(self):
        t = self.top
        t.box(Rect(0, 0, 1024, 768), BACKGROUND)
        t.box(Rect(0, 0, 1024, 8), PURPLE)
        if self.matrix:
            n = len(self.matrix)
            size = 510 // n
            left = (1024 - n*size)//2
            t.box(Rect(left, 94, n*size, n*size), (255,255,255,255))
            for y, row in enumerate(self.matrix):
                for x, black in enumerate(row):
                    if black:
                        t.box(Rect(left+x*size, 94+y*size, size, size), (0,0,0,255))
            t.text('twitch.tv/activate     /     '+self.code, 0, 642, center=1024)
        else:
            t.text('B U T T E R F L Y O S    /    B W I T C H', 0, 78, ACCENT, True, center=1024)
            for i, height in enumerate((44, 98, 140, 72, 116, 180, 110, 68, 136, 98, 44)):
                t.box(Rect(350+30*i, 290-height//2, 23, height), PURPLE if i%2 else ACCENT)
            t.text(self.name or 'Watch Twitch on the top screen', 0, 453, center=1024)
            t.text('Choose a channel below   /   Up to '+str(self.limit)+'p', 0, 525, MUTED, True, center=1024)
            t.text('Last watched   •   '+self.last if self.last else 'Local favorites   •   Live channels', 0, 666, GREEN, True, center=1024)
        sdl.RenderPresent(t.renderer)

    def turn(self, delta):
        self.page += delta
        self.focus = 1

    def type_key(self, c):
        if c == 'clear':
            self.name = ''
        elif c == 'del':
            self.name = self.name[:-1]
        elif len(self.name) < 25:
            self.name += c

    def quit(self):
        self.running = False

    def handle(self, event):
        if event.type == sdl.EVENT_QUIT:
            self.quit()
        elif event.type == sdl.EVENT_MOUSEBUTTONDOWN:
            m = C.cast(C.byref(event), C.POINTER(sdl.MouseButtonEvent)).contents
            if m.windowID == self.bottom.id and m.button == 1:
                for rect, action in self.buttons:
                    if rect.x <= m.x < rect.x+rect.w and rect.y <= m.y < rect.y+rect.h:
                        action()
                        break
        elif event.type == 0x652 and event.data[12] == 5:
            self.menu_held = False
        elif event.type == 0x651 and self.buttons:
            key = event.data[12]
            if key == 5:
                self.menu_held = True
            elif key == 6 and self.menu_held:
                self.quit()
            elif key == 0:
                self.back()
            elif key == 1:
                self.buttons[self.focus % len(self.buttons)][1]()
            elif key in (11, 12, 13, 14):
                self.move(key)
        elif event.type == 0x300 and int.from_bytes(bytes(event.data)[20:24], 'little') == 27:
            self.back()
        elif event.type != 0x200:
            return
        self.dirty = True

    def move(self, key):
        def xy(r):
            return r.x+r.w//2, r.y+r.h//2
        x,y = xy(self.buttons[self.focus % len(self.buttons)][0])
        choices = []
        for i,(rect, _) in enumerate(self.buttons):
            a,b = xy(rect)
            forward, offset = {11:(y-b,x-a),12:(b-y,x-a),13:(x-a,y-b),14:(a-x,y-b)}[key]
            if forward > 0:
                choices.append((forward*forward + 3*offset*offset, i))
        if choices:
            self.focus = min(choices)[1]

    def run(self):
        event = sdl.Event()
        wait = bind('SDL_WaitEventTimeout', C.c_int, C.POINTER(sdl.Event), C.c_int)
        if not sdl._sdl.SDL_InitSubSystem(0x2000):
            self.pad = bind('SDL_GameControllerOpen', C.c_void_p, C.c_int)(0)
        while self.running:
            try:
                self.tick()
                if self.dirty:
                    self.draw()
                    self.dirty = False
                if wait(C.byref(event), 60):
                    self.handle(event)
            except (ValueError, OSError, AccountError) as err:
                self.status = str(err)[:66] if isinstance(err, (ValueError, AccountError)) else 'Could not complete that action.'
                self.dirty = True

    def close(self):
        self.cancel()
        if self.playback:
            self.playback.close()
        if self.top:
            self.top.close()
        if self.pad:
            bind('SDL_GameControllerClose', None, C.c_void_p)(self.pad)


def main():
    os.umask(0o077)
    os.environ['SDL_VIDEO_WAYLAND_WMCLASS'] = 'butterflyos-bwitch'
    sdl.SetHint(b'SDL_TOUCH_MOUSE_EVENTS', b'1')
    sdl.SetHint(b'SDL_MOUSE_TOUCH_EVENTS', b'0')
    if sdl.Init(sdl.INIT_VIDEO | sdl.INIT_EVENTS) or sdl.TTF_Init():
        raise RuntimeError(sdl.error())
    sdl._sdl.SDL_ShowCursor(0)
    bottom = Screen(BOTTOM)
    app = Bwitch(bottom)
    signal.signal(signal.SIGTERM, lambda *_: app.quit())
    try:
        app.run()
    finally:
        app.close()
        bottom.close()
        sdl.TTF_Quit()
        sdl.Quit()


if __name__ == '__main__':
    main()
