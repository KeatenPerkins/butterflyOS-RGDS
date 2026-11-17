#!/usr/bin/env python3
"""Run on RGDS to retest the dual menu without changing baseline touch routing."""
from pathlib import Path
import shutil,subprocess,xml.etree.ElementTree as ET
state=Path('/storage/.cache/butterflyos-ui-before-drastic-isolation-20261116')
baseline=Path('/storage/.cache/butterflyos-drastic-known-good-20261116')
es=Path('/storage/.config/emulationstation')
unit=Path('/run/systemd/system/essway.service.d/90-butterflyos-ui.conf')
for p in [state/'es_settings.cfg',state/'es_systems.cfg',state/'90-butterflyos-ui.conf',baseline/'config']:
 if not p.is_file():raise SystemExit('Missing saved state: '+str(p))
if subprocess.run(['pidof','drastic','retroarch'],stdout=subprocess.DEVNULL).returncode==0:
 raise SystemExit('Exit the game before restoring the menu')
subprocess.run(['systemctl','stop','essway'],check=True)
try:
 for name in ('es_settings.cfg','es_systems.cfg'):
  dst=es/name
  if dst.is_symlink():dst.unlink()
  shutil.copy2(state/name,dst)
 cfg=ET.parse(es/'es_settings.cfg');root=cfg.getroot()
 setting=next((e for e in root if e.get('name')=='DisableTouchscreen'),None)
 if setting is None:setting=ET.SubElement(root,'bool',name='DisableTouchscreen')
 setting.set('value','true')
 cfg.write(es/'es_settings.cfg',encoding='utf-8',xml_declaration=True)
 s=(baseline/'config').read_text().replace(', output DSI-1 power off','')
 s+='''
# Stage one: dual-menu display only; retain baseline touch calibration and seat.
for_window [title="ButterflyOS Bottom"] move window to output DSI-1, fullscreen enable, focus output DSI-2
for_window [title="ButterflyOS Bottom"] output DSI-1 power on
seat * hide_cursor 1
'''
 Path('/storage/.config/sway/config').write_text(s)
 unit.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(state/'90-butterflyos-ui.conf',unit)
 subprocess.run(['systemctl','daemon-reload'],check=True)
 subprocess.run(['bash','-lc','. /etc/profile; swaymsg reload'],check=True)
finally:
 subprocess.run(['systemctl','start','essway'],check=True)
print('Dual menu restored for button testing; emulator input settings unchanged; menu touch temporarily disabled.')
