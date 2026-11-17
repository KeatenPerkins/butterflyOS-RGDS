from pathlib import Path
import subprocess,time
out=Path('/tmp/rgds-controls-probe');out.mkdir(exist_ok=True)
args=['busctl','call','org.shadowblip.InputPlumber','/org/shadowblip/InputPlumber/devices/target/keyboard0','org.shadowblip.Input.Keyboard','SendKey','sb']
def key(n):
 subprocess.run(args+[n,'true'],check=True,timeout=4);time.sleep(.12)
 subprocess.run(args+[n,'false'],check=True,timeout=4);time.sleep(1)
def capture(n):
 for panel,label in [('DSI-2','top'),('DSI-1','bottom')]:
  subprocess.run(['bash','-lc','. /etc/profile; grim -o '+panel+' '+str(out/(n+'-'+label+'.png'))],check=True)
 print(n,flush=True)
capture('01-home')
key('KEY_RIGHT');capture('02-dpad-right')
key('KEY_LEFT');capture('03-dpad-left')
key('KEY_DOWN');key('KEY_DOWN');capture('04-scroll')
key('KEY_Q');capture('05-l1-settings')
key('KEY_DOWN');capture('06-settings-down')
key('KEY_W');capture('07-r1-games')
subprocess.run(['tar','-czf','/tmp/rgds-controls-probe.tar.gz','-C','/tmp','rgds-controls-probe'],check=True)
