# SPDX-License-Identifier: GPL-2.0-only
"""Local, UTF-8 music playlists stored beside the media library."""
import os
from pathlib import Path
import tempfile

AUDIO = frozenset('.aac .ac3 .dts .eac3 .flac .m4a .mka .mp3 .ogg .opus .wav .wma .wv'.split())


class Playlists:
    def __init__(self, root, music_roots):
        self.root = root
        self.music_roots = tuple(path.resolve() for path in music_roots)
        if self.root.is_symlink():
            raise ValueError('The Playlists folder must be on the OS card.')
        self.root.mkdir(parents=True, exist_ok=True)

    def list(self):
        return sorted((path for path in self.root.glob('*.m3u8')
                       if path.is_file() and not path.is_symlink()),
                      key=lambda path: path.name.casefold())

    def playlist_path(self, name):
        name = name.strip()
        if (not name or name.startswith('.') or len(name.encode()) > 120 or
                any(c in name for c in '/\\') or any(ord(c) < 32 for c in name)):
            raise ValueError('Enter a playlist name without slashes or control characters.')
        return self.root / (name + '.m3u8')

    def track(self, path):
        if any(c in str(path) for c in '\r\n'):
            raise ValueError('Track filenames must fit on one line.')
        path = Path(os.path.abspath(path))
        if (path.suffix.lower() not in AUDIO or
                not any(root in path.resolve().parents for root in self.music_roots)):
            raise ValueError('Choose a local audio file from Media.')
        return path

    def read(self, path):
        if path not in self.list():
            raise ValueError('This playlist is no longer available.')
        return [Path(os.path.abspath(path.parent / line))
                for line in path.read_text(encoding='utf-8-sig').splitlines()
                if line and not line.startswith('#')]

    def remove_missing(self, path):
        tracks = self.read(path)
        remaining = []
        for track in tracks:
            try:
                track.stat()
            except (FileNotFoundError, NotADirectoryError):
                continue
            remaining.append(track)
        if remaining != tracks:
            self.save(path, remaining)
        return remaining, len(tracks) - len(remaining)

    def save(self, path, tracks, create=False):
        if path.is_symlink() or path.parent != self.root:
            raise ValueError('Invalid playlist path.')
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n',
                                         dir=self.root, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write('#EXTM3U\n')
                for track in tracks:
                    if any(c in str(track) for c in '\r\n'):
                        raise ValueError('Track filenames must fit on one line.')
                    relative = os.path.relpath(track, self.root)
                    stream.write('./' + relative + '\n')
                stream.flush()
                os.fsync(stream.fileno())
                if create:
                    try:
                        os.link(temporary, path)
                    except FileExistsError as error:
                        raise ValueError('A playlist with that name already exists.') from error
                else:
                    os.replace(temporary, path)
            finally:
                temporary.unlink(missing_ok=True)

    def available_tracks(self, roots, excluded):
        seen = {track.resolve() for track in excluded}
        tracks = []
        for root in roots:
            for candidate in sorted(root.rglob('*'), key=lambda path: (str(path).casefold(), str(path))):
                if candidate.suffix.lower() not in AUDIO or not candidate.is_file():
                    continue
                try:
                    track = self.track(candidate)
                except ValueError:
                    continue
                resolved = track.resolve()
                if resolved not in seen:
                    tracks.append(track)
                    seen.add(resolved)
        return tracks

    def add(self, path, track):
        return bool(self.add_tracks(path, [track]))

    def add_tracks(self, path, additions):
        tracks = self.read(path)
        seen = {track.resolve() for track in tracks}
        count = 0
        for candidate in additions:
            track = self.track(candidate)
            if not track.is_file():
                raise ValueError('That track is no longer available.')
            resolved = track.resolve()
            if resolved not in seen:
                tracks.append(track)
                seen.add(resolved)
                count += 1
        if count:
            self.save(path, tracks)
        return count
