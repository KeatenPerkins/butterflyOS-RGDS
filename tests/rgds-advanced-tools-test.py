#!/usr/bin/env python3
"""Compile the actual launcher predicate and check the packaged Tools catalog."""
import json
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
source = next((ROOT / 'source/rocknix/build.ROCKNIX-RK3566.aarch64/build').glob('emulationstation-*/es-app/src/FileData.cpp'))
text = source.read_text()
start = text.index('static bool butterflyAdvancedLauncher(')
end = text.index('\n}\n', start) + 3
predicate = text[start:end]
cases = [('Start HATARISA.sh', 'Emulator', True),
         ('Start 64bit Retroarch.sh', 'Emulator', True),
         ('Start PortMaster.sh', 'Emulator', False),
         ('Start ScummVM.sh', 'Emulator', False),
         ('Scan ScummVM Games.sh', 'Emulator', False),
         ('Start M8C.sh', 'Tool', True),
         ('Mount NFS.sh', 'tool', True),
         ('cloud_backup.sh', 'Script', True),
         ('cloud_restore.sh', 'Script', True),
         ('Remove ._ Files.sh', 'Tool', True),
         ('Scan id Tech Games.sh', 'Tool', True),
         ('Web File Transfer.sh', 'Tool', False),
         ('commander.sh', 'Tool', False)]
manifest = ET.parse(ROOT / 'source/rocknix/projects/ROCKNIX/packages/misc/modules/sources/gamelist.xml')
for game in manifest.findall('game'):
    filename = Path(game.findtext('path')).name
    if filename.startswith('Start ') and game.findtext('genre') == 'Emulator':
        cases.append((filename, game.findtext('genre'), filename != 'Start ScummVM.sh'))
checks = '\n'.join('if (butterflyAdvancedLauncher(%s, %s) != %s) return %d;' %
                   (json.dumps(name), json.dumps(genre), str(expected).lower(), index + 1)
                   for index, (name, genre, expected) in enumerate(cases))
with tempfile.TemporaryDirectory() as temporary:
    cpp = Path(temporary) / 'test.cpp'
    binary = Path(temporary) / 'test'
    cpp.write_text('#include <string>\n' + predicate + '\nint main() {\n' + checks + '\nreturn 0;\n}\n')
    subprocess.run(['g++', '-std=c++17', str(cpp), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print('PASS:', len(cases), 'launcher and exception checks against the actual C++ predicate')
