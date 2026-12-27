# SPDX-License-Identifier: GPL-2.0-or-later
"""Streamlink subprocess. stdout is media, stderr only carries fixed status lines."""
import logging
import re
import sys

HEIGHTS = (160, 360, 480, 720)


def channel(value):
    value = value.strip().lower()
    if not re.fullmatch('[a-z0-9_]{1,25}', value):
        raise ValueError('Enter a Twitch channel name, without a URL.')
    return value


def choose(keys, limit):
    # Never silently choose "best", audio-only or a higher resolution.
    choices = []
    for key in keys:
        match = re.fullmatch(r'(\d+)p(\d+)?', key)
        if match and 0 < int(match[1]) <= limit:
            choices.append((int(match[1]), -int(match[2] or 30), key))
    return max(choices)[2] if choices else None


def status(line):
    print(line, file=sys.stderr, flush=True)


class Breaks(logging.Handler):
    def emit(self, record):
        if 'Detected advertisement break' in record.getMessage():
            status('break')


def watch(name, height):
    from streamlink import Streamlink
    logger = logging.getLogger('streamlink.plugins.twitch')
    logger.addHandler(Breaks())
    logger.setLevel(logging.INFO)
    session = Streamlink()
    session.set_option('http-timeout', 12)
    session.set_option('stream-segment-threads', 2)
    session.set_option('ringbuffer-size', 4 * 1024 * 1024)
    session.set_option('stream-timeout', 120)
    streams = session.streams('https://www.twitch.tv/' + channel(name))
    if not streams:
        status('offline')
        return 1
    quality = choose(streams, height)
    if not quality:
        status('quality')
        return 1
    status('selected ' + quality)
    stream = streams[quality].open()
    try:
        while True:
            data = stream.read(32768)
            if not data:
                break
            sys.stdout.buffer.write(data)
    finally:
        stream.close()
    return 0


if __name__ == '__main__':
    try:
        sys.exit(watch(sys.argv[1], int(sys.argv[2])))
    except BrokenPipeError:
        import os
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)
    except ImportError as exc:
        status('missing ' + str(exc.name))
        sys.exit(2)
    except Exception as exc:
        status('error ' + type(exc).__name__)
        sys.exit(1)
