"""Relink just the original-model wizard in an isolated build directory."""
from pathlib import Path
import shlex
import subprocess
import sys

build, work = (Path(p).resolve() for p in sys.argv[1:])
root, = (build / 'build').glob('emulationstation-ed934776*')
cwd = root / '.aarch64-rocknix-linux-gnu'
tools = build / 'toolchain/bin'
source = root / 'es-app/src/guis/GuiMenu.cpp'
work.mkdir(exist_ok=True)
patched = work / 'GuiMenu.cpp'
subprocess.run(['patch','--fuzz=0','-o',patched,source,Path(__file__).resolve().with_name('wizard.patch')],check=True)
obj = 'es-app/CMakeFiles/emulationstation.dir/src/guis/GuiMenu.cpp.o'
commands = subprocess.check_output([tools/'ninja','-t','commands'],cwd=cwd,text=True)
compile_cmd, link = [shlex.split(c) for c in commands.splitlines() if obj in c.split()]
assert link[:2] == [':','&&'] and link[-2:] == ['&&',':']
for args in (compile_cmd, link[2:-2]):
    assert args[0].endswith('linux-gnu-g++')
    args[0] += '-16.2.0'
    args = [str(work/'GuiMenu.o') if a == obj else str(work/'GuiMenu.d') if a == obj+'.d'
            else str(patched) if a == str(source) else str(work/'emulationstation') if a == str(root/'emulationstation')
            else a for a in args]
    assert Path(args[args.index('-o')+1]).parent == work
    args.append('-I'+str(source.parent))
    subprocess.run(args, cwd=cwd, check=True)
subprocess.run([tools/'aarch64-rocknix-linux-gnu-strip',work/'emulationstation'],check=True)
