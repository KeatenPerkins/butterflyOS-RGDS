from pathlib import Path
import subprocess,time,json
out=Path('/tmp/rgds-navigation-probe');out.mkdir(exist_ok=True)
args=['busctl','call','org.shadowblip.InputPlumber','/org/shadowblip/InputPlumber/devices/target/keyboard0','org.shadowblip.Input.Keyboard','SendKey','sb']
def key(name):
 subprocess.run(args+[name,'true'],check=True,timeout=4)
 time.sleep(.12)
 subprocess.run(args+[name,'false'],check=True,timeout=4)
 time.sleep(.6)
def capture(name,both=False):
 for display,label in ([('DSI-2','top'),('DSI-1','bottom')] if both else [('DSI-1','bottom')]):
  subprocess.run(['bash','-lc','. /etc/profile; grim -o '+display+' '+str(out/(name+'-'+label+'.png'))],check=True)
 print(name,flush=True)
capture('01-home',True)
key('KEY_X');capture('02-games-browser')
key('KEY_LEFT');capture('03-settings',True)
key('KEY_DOWN');capture('04-settings-down')
key('KEY_UP');key('KEY_X');capture('05-game-settings')
key('KEY_Z');capture('06-settings-return')
key('KEY_RIGHT');capture('07-home-return',True)
(out/'notes.json').write_text(json.dumps({'input':'InputPlumber virtual keyboard','actions':'X accepts using loaded Keyboard mapping; enter Games browser; Left Settings; Down; Up; X Game Settings; Z Back; Right Games','result':'Screenshots require visual inspection; physical controls not qualified by this probe'},indent=2))
subprocess.run(['tar','-czf','/tmp/rgds-navigation-probe.tar.gz','-C','/tmp','rgds-navigation-probe'],check=True)
