# SPDX-License-Identifier: GPL-2.0-or-later
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading

from stream import channel, HEIGHTS


class Playback:
    def __init__(self, name, limit, messages):
        if limit not in HEIGHTS:
            raise ValueError('Invalid quality')
        self.name = channel(name)
        self.messages = messages
        self.temp = tempfile.TemporaryDirectory(prefix='bwitch-')
        self.ipc = self.temp.name + '/mpv.sock'
        self.player = self.source = None
        try:
            self.source = subprocess.Popen([sys.executable, '-B', str(Path(__file__).with_name('stream.py')),
                                            self.name, str(limit)], stdin=subprocess.DEVNULL,
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.player = subprocess.Popen([
                'mpv', '--no-config', '--no-terminal', '--no-input-default-bindings',
                '--input-ipc-server=' + self.ipc, '--title=ButterflyOS Bwitch Video',
                '--force-window=immediate', '--border=no', '--osc=no', '--ytdl=no',
                '--cache=yes', '--demuxer-max-bytes=8MiB', '--demuxer-max-back-bytes=1MiB',
                '--hwdec=auto-safe', '--', '-'], stdin=self.source.stdout,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.source.stdout.close()
            threading.Thread(target=self.monitor, daemon=True).start()
        except Exception:
            self.close()
            raise

    def monitor(self):
        for line in self.source.stderr:
            text = line.decode(errors='replace').strip()
            if text.startswith(('selected ', 'error ', 'missing ')) or text in ('break','offline','quality'):
                self.messages.put((self, text))

    def command(self, *args):
        with socket.socket(socket.AF_UNIX) as sock:
            sock.settimeout(.3)
            sock.connect(self.ipc)
            sock.sendall(json.dumps(dict(command=args)).encode() + b'\n')
            return json.loads(sock.makefile('rb').readline(8192)).get('data')

    def close(self):
        for proc in (self.player, self.source):
            if proc and proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=.6)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
        self.temp.cleanup()
