from pathlib import Path
import subprocess
D=Path('/storage/.config/butterflyos-touch-test')
if subprocess.run(['pidof','drastic','retroarch'],stdout=subprocess.DEVNULL).returncode==0:raise SystemExit('Exit game first')
base=(D/'config.before').read_text()
base='\n'.join(line for line in base.splitlines() if not ('seat seat1 attach' in line and 'Goodix' in line))+'\n'
base+='\nseat seat1 attach 1046:911:Goodix_Capacitive_TouchScreen\n'
(D/'game.conf').write_text(base+'input "1046:911:Goodix_Capacitive_TouchScreen" calibration_matrix 0.5 0 0.5 0 1 0\ninput "1046:911:Goodix_Capacitive_TouchScreen" map_to_output DSI-2\n')
(D/'menu.conf').write_text(base+'input "1046:911:Goodix_Capacitive_TouchScreen" calibration_matrix 1 0 0 0 1 0\ninput "1046:911:Goodix_Capacitive_TouchScreen" map_to_output DSI-1\n')
p=D/'run-game.sh';s=p.read_text();s='\n'.join(line for line in s.splitlines() if 'seat seat0 detach' not in line)+'\n';s=s.replace('/usr/bin/runemu.sh "$@"',"swaymsg 'focus output DSI-2' >> \"$D/handoff.log\" 2>&1\n/usr/bin/runemu.sh \"$@\"")
p.write_text(s);p.chmod(0o755)
subprocess.run(['systemctl','stop','essway'],check=True)
Path('/storage/.config/sway/config').write_text((D/'menu.conf').read_text())
subprocess.run(['systemctl','restart','sway'],check=True)
subprocess.run(['systemctl','start','essway'],check=True)
print('Single touch seat; menu/game mapping handoff ready for physical testing.')
