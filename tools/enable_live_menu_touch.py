#!/usr/bin/env python3
"""Retest menu touch using the original touch seat and per-window calibration."""
from pathlib import Path
import subprocess,xml.etree.ElementTree as ET
baseline=Path('/storage/.cache/butterflyos-stage-one-good-20261116')
if subprocess.run(['pidof','drastic','retroarch'],stdout=subprocess.DEVNULL).returncode==0:
 raise SystemExit('Exit the game before changing menu touch')
if not (baseline/'config').is_file():raise SystemExit('Missing passing stage-one configuration')
subprocess.run(['systemctl','stop','essway'],check=True)
try:
 s=(baseline/'config').read_text()
 s+='''
# Stage two: menu defaults survive the frontend-triggered compositor reload.
input "1046:911:Goodix_Capacitive_TouchScreen" calibration_matrix 1 0 0 0 1 0
input "1046:911:Goodix_Capacitive_TouchScreen" map_to_output DSI-1
for_window [title="ButterflyOS Bottom"] input "1046:911:Goodix_Capacitive_TouchScreen" calibration_matrix 1 0 0 0 1 0, input "1046:911:Goodix_Capacitive_TouchScreen" map_to_output DSI-1
for_window [app_id="drastic"] input "1046:911:Goodix_Capacitive_TouchScreen" calibration_matrix 0.5 0 0.5 0 1 0, input "1046:911:Goodix_Capacitive_TouchScreen" map_to_output DSI-2
'''
 Path('/storage/.config/sway/config').write_text(s)
 p=Path('/storage/.config/emulationstation/es_settings.cfg');tree=ET.parse(p)
 for e in tree.getroot():
  if e.get('name')=='DisableTouchscreen':e.set('value','false')
 tree.write(p,encoding='utf-8',xml_declaration=True)
 subprocess.run(['bash','-lc','. /etc/profile; swaymsg reload'],check=True)
finally:
 subprocess.run(['systemctl','start','essway'],check=True)
print('Menu touch enabled; original input seat and per-emulator mapping retained.')
