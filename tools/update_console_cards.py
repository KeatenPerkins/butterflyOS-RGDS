#!/usr/bin/env python3
"""Build labeled console cards while preserving original console artwork."""
from pathlib import Path
import argparse
import subprocess
import base64
import textwrap
import tempfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos'
systems=ET.parse(ROOT/'source/rocknix/build.ROCKNIX-RK3566.aarch64/image/system/usr/config/emulationstation/es_systems.cfg')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('systems', nargs='*', help='Generate only these theme keys')
selected = set(parser.parse_args().systems)
available = {system.findtext('theme') or system.findtext('name')
             for system in systems.getroot().findall('system') if system.findtext('group') == 'games'}
if selected - available:
    parser.error('Unknown game theme key: ' + ', '.join(sorted(selected - available)))
# Separate shelves can share a physical device without sharing the card label.
ART_ALIASES = {
    'gbh': 'gb', 'gbch': 'gbc', 'gbah': 'gba', 'ggh': 'gamegear',
    'genh': 'genesis', 'megadriveh': 'megadrive', 'nesh': 'nes', 'snesh': 'snes',
    'ios': 'phone', 'j2me': 'phone',
    'megacd': 'segacd', 'megadrivejp': 'megadrive', 'snes-msu1': 'snes',
    'videopac': 'odyssey2', 'wiiware': 'wii',
    'pc': 'retro-pc', 'pc88': 'retro-pc', 'pc98': 'retro-pc', 'x68000': 'retro-pc',
    'atari800': 'keyboard-computer', 'bbcmicro': 'keyboard-computer',
    'bk': 'keyboard-computer', 'moto': 'keyboard-computer',
    'msx2': 'keyboard-computer', 'x1': 'keyboard-computer',
    'c16': 'commodore-keyboard', 'vic20': 'commodore-keyboard',
    'chip-8': 'virtual-platform', 'tic80': 'virtual-platform',
    'vircon32': 'virtual-platform', 'wasm4': 'virtual-platform',
    'idtech': 'game-engine', 'zmachine': 'game-engine',
}
TOOL_ART = {
    'scummvm': PACKAGE.parents[2]/'misc/modules/sources/images/scummvm.png',
}
assets=PACKAGE/'files/assets'
out=assets/'console-cards';out.mkdir(exist_ok=True)
seen=set()
for system in systems.getroot().findall('system'):
 if system.findtext('group')!='games':continue
 key=system.findtext('theme') or system.findtext('name')
 if key in seen or (selected and key not in selected):continue
 seen.add(key)
 title=system.findtext('fullname') or key
 art=assets/'systems'/('arcade.png' if system.findtext('hardware') == 'arcade' else '_default.png')
 art_key = ART_ALIASES.get(key, key)
 for name in (f'systems/{art_key}.png',f'menu/{art_key}.svg',f'menu/{art_key}.png',f'menu/{art_key}-card.png'):
  if (assets/name).is_file():art=assets/name
 art = TOOL_ART.get(key, art)
 mime='image/svg+xml' if art.suffix=='.svg' else 'image/png'
 relative='data:'+mime+';base64,'+base64.b64encode(art.read_bytes()).decode('ascii')
 lines=textwrap.wrap(title,width=24,break_long_words=False) if len(title)>24 else [title]
 font=min(32 if len(lines)==1 else 25,580/max(map(len,lines)))
 text=''.join(f'<tspan x="200" y="{250 if len(lines)==1 else 234+27*j}">{escape(line)}</tspan>' for j,line in enumerate(lines))
 svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="280" viewBox="0 0 400 280">
<image href="{escape(relative)}" x="35" y="5" width="330" height="195" preserveAspectRatio="xMidYMid meet"/>
<rect x="20" y="211" width="360" height="57" rx="11" fill="#121a36" stroke="#304565" stroke-width="3"/>
<text x="200" y="250" text-anchor="middle" fill="#fff" font-family="Liberation Sans,sans-serif" font-size="{font:.2f}" font-weight="700">{text}</text>
</svg>'''
 with tempfile.NamedTemporaryFile(suffix='.svg',mode='w') as source:
  source.write(svg);source.flush()
  subprocess.run(['rsvg-convert','-w','1200','-h','840','-o',str(out/(key+'.png')),source.name],check=True)
print('Rendered',len(seen),'console cards')
for variant in ('files','white-files'):
 p=PACKAGE/variant/'theme.xml';s=p.read_text();needle='<path>./assets/menu/${system.theme}-card.png</path>'
 assert needle in s
 extra='<path>./assets/console-cards/${system.theme}.png</path>'
 if extra not in s:s=s.replace(needle,needle+'\n      '+extra)
 p.write_text(s)
