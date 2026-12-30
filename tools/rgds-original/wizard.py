"""Relink just the original-model wizard in an isolated build directory."""
from pathlib import Path
import shlex
import subprocess
import sys

build, work = (Path(p).resolve() for p in sys.argv[1:])
root, = (build / 'build').glob('emulationstation-ed934776*')
cwd = root / '.aarch64-rocknix-linux-gnu'
tools = build / 'toolchain/bin'
work.mkdir(exist_ok=True)
commands = subprocess.check_output([tools/'ninja','-t','commands'],cwd=cwd,text=True)
objects = {}
for name, patch in [('GuiMenu','wizard.patch'), ('GuiWifi','wifi.patch')]:
    source = root / 'es-app/src/guis' / (name+'.cpp')
    patched = work / source.name
    subprocess.run(['patch','--fuzz=0','-o',patched,source,Path(__file__).resolve().with_name(patch)],check=True)
    obj = 'es-app/CMakeFiles/emulationstation.dir/src/guis/'+name+'.cpp.o'
    compile_cmd, link = [shlex.split(c) for c in commands.splitlines() if obj in c.split()]
    assert link[:2] == [':','&&'] and link[-2:] == ['&&',':']
    objects[obj] = str(work/(name+'.o'))
    paths = {obj:objects[obj], obj+'.d':str(work/(name+'.d')), str(source):str(patched)}
    assert str(source) in compile_cmd
    args = [paths.get(a,a) for a in compile_cmd]
    assert args[0].endswith('linux-gnu-g++') and Path(args[args.index('-o')+1]).parent == work
    args[0] += '-16.2.0'
    subprocess.run(args+['-I'+str(source.parent)], cwd=cwd, check=True)
assert all(obj in link for obj in objects)
objects[str(root/'emulationstation')] = str(work/'emulationstation')
args = [objects.get(a,a) for a in link[2:-2]]
assert args[0].endswith('linux-gnu-g++') and Path(args[args.index('-o')+1]).parent == work
args[0] += '-16.2.0'
subprocess.run(args,cwd=cwd,check=True)
subprocess.run([tools/'aarch64-rocknix-linux-gnu-strip',work/'emulationstation'],check=True)
