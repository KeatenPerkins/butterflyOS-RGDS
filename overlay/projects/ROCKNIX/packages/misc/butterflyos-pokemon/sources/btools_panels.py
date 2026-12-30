# SPDX-License-Identifier: GPL-2.0-or-later
"""Return Sway desktop rectangles, independent of SDL's logical canvas."""
import json
import os
from pathlib import Path
import subprocess


def panels(layout, platform):
    top = bottom = (0, 0, 640, 480)
    if layout == 'dual':
        w, h = (640, 480) if platform == 'rgds' else (1024, 768)
        top, bottom = (0, 0, w, h), (w, 0, w, h)
        try:
            state = Path('/storage/.config/sway/butterflyos-touch')
            names = [(state / role).read_text().strip() for role in ('primary', 'secondary')]
            data = subprocess.check_output(['swaymsg', '-r', '-t', 'get_outputs'],
                                           timeout=0.6, stderr=subprocess.DEVNULL)
            rects = {o['name']: tuple(o['rect'][k] for k in ('x', 'y', 'width', 'height'))
                     for o in json.loads(data) if o.get('active')}
            if names[0] != names[1] and all(all(type(n) is int for n in rects[name])
                                            and min(rects[name][2:]) > 0 for name in names):
                top, bottom = (rects[name] for name in names)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
            pass
    top = tuple(int(os.environ.get('BTOOLS_WINDOW_' + key, value))
                for key, value in zip(('X', 'Y', 'WIDTH', 'HEIGHT'), top))
    return top, bottom
