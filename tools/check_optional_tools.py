#!/usr/bin/env python3
"""Reject RG DS images that accidentally include optional Btool installations."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def check(root):
    paths = [
        'usr/bin/butterflyos-save-trade',
        'usr/bin/butterflyos-save-trade-sdl.py',
        'usr/bin/butterflyos-bdex-sdl.py',
        'usr/bin/butterflyos-bslap.py',
        'usr/share/bslap/backend.json',
        'usr/libexec/bslap/retroarch',
        'usr/lib/libretro/gpsp_bslap_libretro.so',
        'usr/lib/libretro/gambatte_bslap_libretro.so',
    ]
    paths += ['usr/config/modules/' + name + '.sh' for name in ('Blink', 'Bdex', 'Bslap')]
    unexpected = [name for name in paths if (root / name).exists() or (root / name).is_symlink()]
    if unexpected:
        raise ValueError('Optional Btools were preinstalled: ' + ', '.join(unexpected))
    config = json.loads((root / 'usr/share/butterflyos/apps/config.json').read_text())
    if config['profile'].get('bundled'):
        raise ValueError('Optional-only image declares bundled Btools')
    if not (root / 'usr/bin/btools').is_file():
        raise ValueError('Missing Add Tools installer')
    metadata = root / 'usr/config/modules/gamelist.xml'
    if metadata.exists():
        for game in ET.parse(metadata).getroot().findall('game'):
            if Path(game.findtext('path', '')).name in ('Blink.sh', 'Bdex.sh', 'Bslap.sh'):
                raise ValueError('Optional Btool appears in default Tools metadata')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    check(parser.parse_args().root)
    print('Optional-only Btools image check passed')
