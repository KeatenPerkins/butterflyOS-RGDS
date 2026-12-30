"""Adapt the released ButterflyOS tool packages for dual-model preview testing."""
import hashlib, json, sys, zipfile
from pathlib import Path

source = Path(__file__).resolve().parents[2] / 'overlay/projects/ROCKNIX/packages/misc/butterflyos-pokemon/sources'
out, catalog, *archives = map(Path, sys.argv[1:])
def sha(b):
    return hashlib.sha256(b).hexdigest()

for path in archives:
    app = next(a for a in json.loads(catalog.read_text())['apps'] if a['id'] == ('youtube' if path.name.startswith('Btube-') else path.name.split('-')[0]))
    variant = next(v for v in app['variants'] if v['platforms'] == ['rgds-plus'])
    if app['id'] not in ('blink','bdex','bslap','pokedaisy','drawing','bwitch','youtube','bananads','peel','mdcompanion') or sha(path.read_bytes()) != variant['sha256']:
        raise ValueError(path)
    with zipfile.ZipFile(path) as z:
        files = {n:z.read(n) for n in z.namelist()}
    manifest = json.loads(files.pop('manifest.json'))
    assert manifest['platform'] == 'rgds-plus'
    manifest['platforms'] = ['rgds-plus','rgds']
    if app['id'] == 'youtube':
        import runpy
        runpy.run_path(str(Path(__file__).with_name('btube-original.py')))['adapt'](files, out.parent/'btube/btdeck')
        app['description'] = 'Experimental YouTube browser for RG DS and RG DS+.'
    elif app['id'] in ('drawing', 'bwitch'):
        # SDL maps pointer events into logical coordinates. Keep PNG and board sizes unchanged.
        module = 'bin/main.py' if app['id'] == 'drawing' else 'bin/display.py'
        main = files[module].decode()
        if app['id'] == 'drawing':
            old = "os.environ.get('BTOOLS_PLATFORM', 'rgds-plus') != 'rgds-plus'"
            assert main.count(old) == 1
            main = main.replace(old, "os.environ.get('BTOOLS_PLATFORM') not in ('rgds', 'rgds-plus')")
            main = main.replace('RG DS Plus', 'RG DS or RG DS Plus')
        assert main.count('sdl.WINDOWPOS_UNDEFINED, SW, SH, sdl.WINDOW_BORDERLESS') == 1
        assert main.count('        self.window = sdl.CreateWindow') == 1
        main = main.replace('sdl.WINDOWPOS_UNDEFINED, SW, SH, sdl.WINDOW_BORDERLESS',
                            "sdl.WINDOWPOS_UNDEFINED, *size, sdl.WINDOW_BORDERLESS")
        main = main.replace('        self.window = sdl.CreateWindow',
                            "        size = (640, 480) if os.environ.get('BTOOLS_PLATFORM') == 'rgds' else (SW, SH)\n"
                            "        self.window = sdl.CreateWindow")
        if app['id'] == 'bwitch':
            assert manifest['version'] == app['version'] == '0.1.0'
            manifest['version'] = app['version'] = '0.1.1'
            import subprocess, tempfile
            patch = Path(__file__).with_name('bwitch-native.patch')
            with tempfile.TemporaryDirectory() as tmp:
                display = Path(tmp)/'display.py'
                display.write_text(main)
                subprocess.run(['patch', '--batch', '--fuzz=0', '-s', str(display), str(patch)], check=True)
                main = display.read_text()
        compile(main, module, 'exec')
        files[module] = main.encode()
    elif app['id'] in ('blink', 'bdex', 'bslap'):
        ui = 'bin/butterflyos-save-trade-sdl.py'
        lines = files[ui].decode().splitlines(True)
        for i,line in enumerate(lines):
            if line.startswith('        self.window = self.sdl.SDL_CreateWindow('):
                lines[i] = '''        from btools_panels import panels
        main_rect, self.art_rect = panels(TOOL_LAYOUT, TOOL_PLATFORM)
        self.window = self.sdl.SDL_CreateWindow(title.encode("utf-8"), *main_rect, flags)
'''
        files[ui] = ''.join(lines).replace('1024, 0, 1024, 768,','*self.art_rect,').encode()
        assert files[ui].count(b'self.art_rect') == 2
        compile(files[ui],ui,'exec')
        files['bin/btools_panels.py'] = (source/'btools_panels.py').read_bytes()
    if app['id'] == 'bdex':
        engine = 'bin/butterflyos-bdex.py'
        original = files[engine].decode()
        local = (source / 'butterflyos-bdex.py').read_text()
        # Keep release-specific path handling and save support outside initialization.
        start = '            existed = self.path.exists()'
        end = '            self.duplicates_removed ='
        helper = local[local.index('def initialize_collection('):local.index('class Store:')]
        code = original[:original.index(start)] + local[local.index(start):local.index(end)] + original[original.index(end):]
        files[engine] = code.replace('class Store:', helper + 'class Store:', 1).encode()
        compile(files[engine], engine, 'exec')
    for n,b in files.items():
        manifest['files'].setdefault(n,{'mode':420})['sha256']=sha(b)
    files['manifest.json']=json.dumps(manifest,sort_keys=True).encode()
    target=out/path.name.replace('rgds-plus','rgds-family')
    if app['id'] == 'bwitch':
        target = target.with_name("bwitch-rgds-family-" + app['version'] + ".zip")
    with zipfile.ZipFile(target,'w') as z:
        for n,b in files.items():
            info=zipfile.ZipInfo(n)
            info.external_attr=(0o100000 | manifest['files'].get(n,{}).get('mode',420))<<16
            z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED)
    icon=target.with_suffix('.icon.png')
    icon.write_bytes(files[manifest['icon']])
    variant.pop('url')
    variant.update(platforms=manifest['platforms'],sha256=sha(target.read_bytes()),size=target.stat().st_size,unpacked_size=sum(map(len,files.values())))
    app.pop('variants')
    app.update(variant=variant, filename=target.name,icon=dict(filename=icon.name,sha256=sha(icon.read_bytes()),size=icon.stat().st_size))
    target.with_suffix('.metadata.json').write_text(json.dumps(app))
    print(target)
