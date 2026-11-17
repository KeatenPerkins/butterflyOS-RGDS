from pathlib import Path
import os,subprocess,time,xml.etree.ElementTree as ET,json
if subprocess.run(['pidof','drastic','retroarch'],stdout=subprocess.DEVNULL).returncode==0:raise SystemExit('Game is open; refusing frontend restart')
p=Path('/storage/.config/emulationstation/es_settings.cfg');binary=Path('/storage/.config/butterflyos-ui/emulationstation');out=Path('/tmp/rgds-idle-test');out.mkdir(exist_ok=True)
def cfg():return ET.parse(p)
def save(tree):tree.write(p,encoding='utf-8',xml_declaration=True)
keys=['ScreenSaverTime','ScreenSaverBehavior'];tree=cfg();original={key:next((dict(e.attrib) for e in tree.getroot() if e.get('name')==key),None) for key in keys}
(out/'original-settings.json').write_text(json.dumps(original))
def stop():subprocess.run(['systemctl','stop','essway'],check=True)
def start():subprocess.run(['systemctl','start','essway'],check=True)
def capture(name):
 for panel,label in [('DSI-2','top'),('DSI-1','bottom')]:
  subprocess.run(['bash','-lc','. /etc/profile; grim -o '+panel+' '+str(out/(name+'-'+label+'.png'))],check=True)
stop()
try:
 os.replace(str(binary)+'.new',binary);binary.chmod(0o755)
 tree=cfg();root=tree.getroot()
 for kind,key,value in [('int','ScreenSaverTime','3000'),('string','ScreenSaverBehavior','black')]:
  e=next((e for e in root if e.get('name')==key),None)
  if e is None:e=ET.SubElement(root,kind,name=key)
  e.set('value',value)
 save(tree);start();time.sleep(10);capture('idle')
 args=['busctl','call','org.shadowblip.InputPlumber','/org/shadowblip/InputPlumber/devices/target/keyboard0','org.shadowblip.Input.Keyboard','SendKey','sb','KEY_DOWN']
 subprocess.run(args+['true'],check=True,timeout=4);time.sleep(.1);subprocess.run(args+['false'],check=True,timeout=4)
 time.sleep(.6);capture('awake')
finally:
 stop();tree=cfg();root=tree.getroot()
 for key,attrs in original.items():
  for e in list(root):
   if e.get('name')==key:root.remove(e)
  if attrs is not None:ET.SubElement(root,'int' if key=='ScreenSaverTime' else 'string',attrs)
 save(tree);start()
subprocess.run(['tar','-czf','/tmp/rgds-idle-test.tar.gz','-C','/tmp','rgds-idle-test'],check=True)
print('Idle/wake captures saved; original screensaver settings restored.')
