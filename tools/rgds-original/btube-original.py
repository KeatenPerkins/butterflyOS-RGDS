"""Adapt Btube 1.0.1's private compositor and input path for both RG DS models."""
from pathlib import Path
import sys, subprocess

def build(root, dest):
    src = (root/'release/production/src/deck/btdeck.c').read_text()
    src = src.replace('enum { W=1024,H=768,N=W*H, FRAME=4*N };','#include <string.h>')
    src = src.replace('int main(void){',"""int main(int argc, char **argv){
 const int compact=argc==2 && !strcmp(argv[1],"--compact");
 const int W=compact?640:1024,H=compact?480:768,N=W*H,FRAME=4*N;""").replace('rgb[N*3]', 'rgb[1024*768*3]')
    i = src.index('   for(int i=0;i<N;i++)')
    j = src.index('   busy[k]=true;',i)
    # Center-sampled bilinear RGB scaling, 8:5 ratio on both axes.
    src = src[:i] + "   if(!compact){\n" + src[i:j] + """   }else for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    int u=16*x+3,v=16*y+3,a=u%10,b=v%10;
    const uint8_t *p=rgb+3*((v/10)*1024+u/10);
    uint32_t pixel=255;
    for(int c=0;c<3;c++){
     int top=p[c]*(10-a)+p[c+3]*a, low=p[3072+c]*(10-a)+p[3075+c]*a;
     pixel=(pixel<<8)|((top*(10-b)+low*b+50)/100);
    }
    dst[y*W+x]=pixel;
   }
""" + src[j:]
    (dest/'btdeck.c').write_text(src)
    subprocess.run([root/'tc/bin/aarch64-rocknix-linux-gnu-gcc-16.2.0','-std=c11','-O2','-Wall','-Werror','-I'+str(root/'obj'),dest/'btdeck.c',root/'obj/xdg.c','-lwayland-client','-o',dest/'btdeck'],check=True)

def adapt(files, deck):
    def edit(name, old, new):
        key='bin/'+name
        assert files[key].count(old.encode())==1, name
        files[key]=files[key].replace(old.encode(),new.encode())
    files['bin/btdeck']=deck.read_bytes()
    # Only customize the private session copy. Never mutate installed files.
    edit('main.py','    for f in stage.rglob',"""    if os.environ.get('BTOOLS_PLATFORM') == 'rgds':
        conf=stage/'sway.conf'
        conf.write_text(conf.read_text().replace('DSI-1 pos 0 768','DSI-1 pos 0 480'))
    for f in stage.rglob""")
    edit('launch-touchpad.sh','systemd-run -p',"""limits='-p MemoryMax=600M -p MemoryHigh=580M'
case "${BTOOLS_PLATFORM:-rgds-plus}" in
 rgds) limits='-p MemoryMax=1536M -p MemoryHigh=1280M' ;;
 rgds-plus) ;;
 *) exit 1 ;;
esac
systemd-run --setenv=BTUBE_MODEL="${BTOOLS_PLATFORM:-rgds-plus}" -p""")
    edit('launch-touchpad.sh','-p MemoryMax=600M -p MemoryHigh=580M '+chr(92),'$limits '+chr(92))
    edit('screen.py',"[str(HERE/'btdeck')]", "[str(HERE/'btdeck')] + (['--compact'] if os.getenv('BTUBE_MODEL')=='rgds' else [])")
    edit('touchdeck.py','import os\n',"import os\nCOMPACT = os.getenv('BTUBE_MODEL') == 'rgds'\n")
    edit('touchdeck.py',"if x.read_text().strip()=='Goodix Capacitive TouchScreen'", "if (not COMPACT or '5-0014' in x.resolve().parts) and x.read_text().strip()=='Goodix Capacitive TouchScreen'")
    edit('touchdeck.py','                            if pressed:',"""                            px=x if not COMPACT else min(1023,max(0,(x*8+4)//5))
                            py=y if not COMPACT else min(767,max(0,(y*8+4)//5))
                            if pressed:""")
    edit('touchdeck.py',"self.down)('pen',x,y)", "self.down)('pen',px,py)")
    edit('touchdeck.py',"self.up('pen',x,y)", "self.up('pen',px,py)")
    for axis in ('dx','dy'):
        edit('touchdeck.py',axis+'*1.5',axis+'*(0.9375 if COMPACT else 1.5)')
    compile(files['bin/touchdeck.py'],'touchdeck.py','exec')

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
