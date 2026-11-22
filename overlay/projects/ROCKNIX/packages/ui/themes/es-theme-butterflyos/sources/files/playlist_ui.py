#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-only
"""Touch and controller controls for RG DS music playlists."""
from pathlib import Path
import signal
import subprocess
import sys
import time

from main import ACCENT, BG, CARD, MUTED, TEXT, Browser, bind
from music_playlists import Playlists
from walkman_panel import ipc

MEDIA = Path('/storage/media')
LEGACY_MEDIA = Path('/storage/roms/mplayer')


class PlaylistBrowser(Browser):
    def __init__(self, track):
        super().__init__()
        self.library = Playlists(MEDIA / 'Playlists', (MEDIA, LEGACY_MEDIA))
        self.track = self.library.track(track) if track else None
        self.history = []
        self.playback = None
        self.start_at = 0
        self.check_at = 0
        self.show_list()

    def current(self):
        return None if self.mode == "keyboard" else super().current()

    def show_list(self):
        self.path = None
        self.mode = 'playlist'
        self.rows = [('New Playlist', None), *[(p.stem, p) for p in self.library.list()]]
        self.selected = self.offset = 0
        self.files.message = f'Adding {self.track.name}' if self.track else 'Choose or create a playlist.'

    def show_tracks(self, path, selected=0):
        self.path = path
        self.mode = 'playlist'
        self.history, removed = self.library.remove_missing(path)
        self.rows = [(p.name if p.is_file() else f'Missing: {p.name}', p) for p in self.history]
        self.selected = min(selected, max(0, len(self.rows) - 1))
        self.offset = max(0, self.selected - 5)
        self.files.message = f'{len(self.rows)} tracks'
        if removed:
            self.files.message += f' · Removed {removed} missing'

    def show_picker(self):
        tracks = self.library.available_tracks((MEDIA / 'Music', LEGACY_MEDIA), self.history)
        self.edit_selection = self.selected
        self.marked = {}
        self.mode = 'picker'
        self.rows = [(track.name, track) for track in tracks]
        self.selected = self.offset = 0
        self.files.message = 'Select tracks to add.' if tracks else 'No more songs available.'

    def toggle_track(self):
        if self.rows:
            _, track = self.rows[self.selected]
            if track in self.marked:
                del self.marked[track]
            else:
                self.marked[track] = None
            self.files.message = f'{len(self.marked)} selected'

    def add_selected(self):
        if self.marked:
            count = self.library.add_tracks(self.path, self.marked)
            self.show_tracks(self.path, self.edit_selection)
            self.files.message = f'Added {count} ' + ('track.' if count == 1 else 'tracks.')

    def back(self):
        if self.mode == 'starting':
            return
        if self.mode == 'keyboard':
            bind('SDL_StopTextInput', None)()
            self.show_list()
        elif self.mode == 'picker':
            self.show_tracks(self.path, self.edit_selection)
        elif self.mode == 'confirm':
            self.mode = 'playlist'
        elif self.path is not None:
            self.show_list()
        else:
            self.running = False

    def accept_name(self):
        try:
            path = self.library.playlist_path(self.name)
            if self.track and not self.track.is_file():
                raise ValueError('That track is no longer available.')
            self.library.save(path, [self.track] if self.track else [], create=True)
            bind('SDL_StopTextInput', None)()
            if self.track:
                self.track = None
            self.show_tracks(path)
        except (OSError, ValueError) as error:
            self.files.message = str(error)

    def open_row(self, play_existing=False):
        if not self.rows:
            return
        _, path = self.rows[self.selected]
        if self.path is not None:
            self.play(self.selected)
        elif path is None:
            self.name = ''
            self.key = 0
            self.mode = 'keyboard'
            bind('SDL_StartTextInput', None)()
        elif self.track:
            added = self.library.add(path, self.track)
            self.track = None
            self.show_tracks(path)
            self.files.message = 'Track added.' if added else 'Track is already in this playlist.'
        else:
            self.show_tracks(path)
            if play_existing:
                self.play()

    def play_playlist(self):
        if self.path is None and self.rows and not self.track:
            _, path = self.rows[self.selected]
            if path:
                self.show_tracks(path)
        if self.path is not None:
            self.play()

    def play(self, index=None):
        selected = self.history[index] if index is not None else None
        self.show_tracks(self.path, index or 0)
        if not self.history:
            self.files.message = 'This playlist is empty. Choose Add Tracks.'
            return
        if selected is None:
            index = 0
        elif selected not in self.history:
            self.files.message = 'That track was removed. Choose another track.'
            return
        elif self.history[index:index + 1] != [selected]:
            index = self.history.index(selected)
        for track in self.history:
            self.library.track(track)
        self.start_command = ['/usr/bin/start_mplayer.sh', str(self.path), 'mplayer', str(index)]
        self.mode = 'starting'
        self.files.message = 'Starting playback…'
        self.start_at = time.monotonic() + .02

    def idle(self, now):
        if self.mode != 'starting' or now < self.start_at or now < self.check_at:
            return
        if self.playback is None:
            try:
                self.playback = subprocess.Popen(self.start_command)
            except OSError as error:
                self.mode = 'playlist'
                self.files.message = str(error)
            return
        status = self.playback.poll()
        if status is not None:
            self.playback = None
            self.mode = 'playlist'
            self.files.message = 'Playback ended.' if status == 0 else 'Could not start playback.'
            return
        self.check_at = now + .12
        try:
            ready = ipc('/tmp/mpvsocket', ['get_property', 'vo-configured'], timeout=.03)
        except (OSError, ValueError):
            ready = False
        if ready or now - self.start_at >= 3:
            self.running = False

    def actions(self):
        if self.path is not None and not self.rows:
            self.show_picker()
            return
        if not self.rows:
            return
        if self.path is None:
            _, path = self.rows[self.selected]
            if path is not None and not self.track:
                self.show_tracks(path)
            return
        self.options = [('Play from beginning', 'play')]
        if self.selected > 0:
            self.options.append(('Move track up', 'up'))
        if self.selected + 1 < len(self.rows):
            self.options.append(('Move track down', 'down'))
        self.options.extend([('Remove track from playlist', 'remove'), ('Add Tracks', 'add')])
        self.choice = 0
        self.mode = 'confirm'

    def action(self, action):
        self.mode = 'playlist'
        if action == 'play':
            self.play()
        elif action == 'add':
            self.show_picker()
        elif action in ('up', 'down', 'remove'):
            index = self.selected
            tracks = list(self.history)
            if action == 'remove':
                tracks.pop(index)
            else:
                adjacent = index + (-1 if action == 'up' else 1)
                tracks[index], tracks[adjacent] = tracks[adjacent], tracks[index]
                index = adjacent
            self.library.save(self.path, tracks)
            self.show_tracks(self.path, index)

    def press(self, key):
        if self.mode == 'starting':
            return
        try:
            if self.mode in ('keyboard', 'confirm') or key == 'back':
                super().press(key)
            elif self.mode == 'picker' and key == 'open':
                self.toggle_track()
            elif self.mode == 'picker' and key == 'start':
                self.add_selected()
            elif self.mode == 'picker' and key == 'actions':
                return
            elif key == 'open':
                self.open_row(play_existing=True)
            elif key == 'actions':
                self.actions()
            elif key == 'start':
                self.play_playlist()
            elif key in ('up', 'down', 'left', 'right'):
                super().press(key)
        except (OSError, ValueError) as error:
            self.files.message = str(error)

    def tap(self, x, y):
        if self.mode == 'starting':
            return
        try:
            if self.mode == 'confirm' and 660 <= y < 750 and x < 320:
                self.back()
            elif self.mode in ('keyboard', 'confirm'):
                super().tap(x, y)
            elif 120 <= y < 552 and 32 <= x < 992:
                index = self.offset + (y - 120) // 72
                if index < len(self.rows):
                    self.selected = index
                    if self.mode == 'picker':
                        self.toggle_track()
                    elif self.path is None:
                        self.open_row()
            elif 570 <= y < 640 and self.mode in ('playlist', 'picker'):
                if x < 512:
                    self.press('left')
                else:
                    self.press('right')
            elif 660 <= y < 750:
                if x < 320:
                    self.back()
                elif self.mode == 'picker':
                    if x >= 684:
                        self.add_selected()
                elif self.path is not None and x < 550:
                    self.show_picker()
                elif self.path is not None and x < 780:
                    self.actions()
                elif self.rows:
                    self.play_playlist()
        except (OSError, ValueError) as error:
            self.files.message = str(error)

    def draw_controller_hints(self):
        if self.mode == 'starting':
            return
        selected = self.rows[self.selected][1] if self.rows else None
        if self.mode == 'confirm':
            hints = [('A', 'Select'), ('B', 'Back')]
        elif self.mode == 'picker':
            hints = [('A', 'Toggle track'), ('Start', 'Add selected'), ('B', 'Back')]
        elif self.path is not None and self.rows:
            hints = [('A', 'Play track'), ('X', 'Track options'), ('B', 'Back')]
        elif self.path is not None:
            hints = [('X', 'Add Tracks'), ('B', 'Back')]
        elif selected is not None:
            hints = [('A', 'Add track' if self.track else 'Play playlist')]
            if not self.track:
                hints.append(('X', 'Edit tracks'))
            hints.append(('B', 'Back'))
        else:
            hints = [('A', 'New playlist'), ('B', 'Back')]

        self.top.box((32, 640, 960, 80), CARD)
        width = 916 // len(hints)
        for index, (button, label) in enumerate(hints):
            x = 54 + index * width
            button_width = 76 if button == 'Start' else 48
            self.top.box((x, 659, button_width, 42), ACCENT)
            self.top.text(button, x + 14, 665, 22, BG)
            self.top.text(label, x + button_width + 16, 664, 28, width=width - button_width - 32)

    def draw(self):
        if self.mode == 'keyboard':
            super().draw()
            return
        self.top.clear()
        self.top.text('Music Playlists', 42, 60, 52, ACCENT)
        self.top.text(self.path.stem if self.path else 'Media', 42, 165, 36)
        self.top.text(self.files.message, 42, 235, 28, MUTED)
        self.draw_controller_hints()
        self.top.present()

        self.bottom.clear()
        if self.mode == 'starting':
            self.bottom.text('Starting playback…', 42, 60, 36, ACCENT)
            self.bottom.present()
            return
        self.bottom.text('Track Options' if self.mode == 'confirm' else
                         'Add Tracks' if self.mode == 'picker' else
                         self.path.stem if self.path else 'Playlists', 32, 42, 36, ACCENT)
        if self.mode == 'confirm':
            for index, (label, _) in enumerate(self.options):
                y = 120 + index * 76
                self.bottom.box((32, y, 960, 68), ACCENT if index == self.choice else CARD)
                self.bottom.text(label, 54, y + 15, color=BG if index == self.choice else TEXT)
        else:
            for index, (label, track) in enumerate(self.rows[self.offset:self.offset+6], self.offset):
                y = 120 + (index - self.offset) * 72
                self.bottom.box((32, y, 960, 64), ACCENT if index == self.selected else CARD)
                if self.mode == 'picker':
                    label = ('[x]  ' if track in self.marked else '[ ]  ') + label
                self.bottom.text(label, 54, y + 14, color=BG if index == self.selected else TEXT, width=916)
            if len(self.rows) > 6:
                for x, label in ((32, 'Previous Page'), (520, 'Next Page')):
                    self.bottom.box((x, 570, 472, 62), CARD)
                    self.bottom.text(label, x + 24, 587)
            buttons = []
            if self.mode == 'picker':
                if self.marked:
                    buttons.append((684, 308, 'Add Selected'))
            elif self.path is not None:
                buttons.append((320, 220, 'Add Tracks'))
                if self.rows:
                    buttons.extend([(550, 220, 'Track Options'), (780, 212, 'Play Playlist')])
            elif not self.track and self.rows[self.selected][1] is not None:
                buttons.append((684, 308, 'Play Playlist'))
            for x, width, label in buttons:
                self.bottom.box((x, 660, width, 80), CARD)
                self.bottom.text(label, x + 18, 687, 24, width=width - 36)
        self.bottom.box((32, 660, 276, 80), CARD)
        self.bottom.text('Back', 56, 685)
        self.bottom.present()


if __name__ == '__main__':
    browser = PlaylistBrowser(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    signal.signal(signal.SIGTERM, lambda *_: setattr(browser, 'running', False))
    signal.signal(signal.SIGINT, lambda *_: setattr(browser, 'running', False))
    browser.run()
    if browser.playback:
        sys.exit(browser.playback.wait())
