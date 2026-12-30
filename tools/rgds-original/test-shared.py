"""Exercise private shared archives with the new and shipped installers."""
import json, runpy, sys
from pathlib import Path
from types import ModuleType

feed, old = map(Path, sys.argv[1:])
suite = runpy.run_path(str(Path(__file__).resolve().parents[2]/'tests/btools-installer-test.py'))
case_type = suite['InstallerTests']
for model in ('rgds', 'rgds-plus', 'legacy-plus'):
    if model == 'legacy-plus':
        legacy = ModuleType('legacy')
        legacy.__file__ = str(old)
        exec(compile(old.read_bytes(), str(old), 'exec'), legacy.__dict__)
        case_type.setUp.__globals__['a'] = legacy
    case = case_type()
    case.setUp()
    try:
        m = case.manager
        m.profile.update(id='rgds-plus' if model=='legacy-plus' else model,
                         tools_directory=str(case.root/'modules'),
                         features=['python3','sdl2','rocknix-storage-v1','bslap-rgds-v1','bananads-runtime-v1','peel-runtime-v1'])
        for n, src in enumerate(sorted(feed.glob('*.metadata.json')), 1):
            app = json.loads(src.read_text())
            ident = app['id']
            variant = app.pop('variant')
            for obj, name in [(variant, app['filename']), (app['icon'], app['icon']['filename'])]:
                obj['url'] = 'https://example.org/'+name
                case.artifacts[obj['url']] = (feed/name).read_bytes()
            app['variants'] = [variant]
            case.catalog_apps = [app]
            case.catalog(n)
            if model == 'rgds':
                m.profile['id']='miyoo-flip'
                with case.assertRaises(suite['a'].AppError):
                    m.install(ident)
                m.profile['id']=model
            m.install(ident)
            directory, _ = m.verify(ident,m.state()['apps'][ident]['current'])
            if ident in ('peel','bananads'):
                assert m.runtime(ident)==str(directory)
            m.change(ident)
            if ident in ('peel','bananads'):
                assert not m.runtime(ident)
            case.artifacts.clear()
            print(model,ident,'OK',flush=True)
        assert n==10
    finally:
        case.doCleanups()
