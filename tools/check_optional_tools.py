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


def check_ds_backend(root):
    forbidden = ('usr/config/drastic', 'usr/lib/superdrastic',
                 'usr/bin/start_drastic.sh', 'usr/bin/start_superdrastic.sh')
    for name in forbidden:
        if (root / name).exists() or (root / name).is_symlink():
            raise ValueError('Excluded DS component in image: ' + name)
    if not (root / 'usr/bin/bananads').is_file():
        raise ValueError('Missing BananaDS executable')
    systems = ET.parse(root / 'usr/config/emulationstation/es_systems.cfg')
    nds = next(system for system in systems.findall('system') if system.findtext('name') == 'nds')
    emulators = nds.findall('emulators/emulator')
    defaults = [(emulator.get('name'), core.text) for emulator in emulators
                for core in emulator.findall('cores/core') if core.get('default') == 'true']
    if defaults != [('bananads', 'bananads-sa')]:
        raise ValueError('Unexpected default DS emulator: ' + repr(defaults))
    if any(emulator.get('name') in {'drastic', 'superdrastic'} for emulator in emulators):
        raise ValueError('Excluded DS emulator still appears in Games')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path)
    check(parser.parse_args().root)
    print('Optional-only Btools image check passed')
