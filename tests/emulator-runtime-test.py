"""Run with the metadata.json produced by prepare_peel.py. No device or live feed needed."""
import json
from pathlib import Path
import runpy
import sys

suite = runpy.run_path(str(Path(__file__).with_name('btools-installer-test.py')))
case = suite['InstallerTests']()
case.setUp()
try:
    metadata = Path(sys.argv[1])
    app = json.loads(metadata.read_text())
    ident = app['id']
    url = 'https://example.org/' + app['filename']
    variant = app.pop('variant')
    variant['url'] = url
    app['variants'] = [variant]
    case.artifacts[url] = (metadata.parent / app['filename']).read_bytes()
    case.artifacts['https://example.org/icon'] = (metadata.parent / app['icon']['filename']).read_bytes()
    app['icon']['url'] = 'https://example.org/icon'
    case.catalog_apps = [app]
    case.catalog()
    manager = case.manager
    error = suite['a'].AppError
    with case.assertRaises(error):
        manager.install(ident)
    manager.profile['features'].append(ident + '-runtime-v1')
    manager.profile['tools_directory'] = str(case.root / 'modules')
    manager.profile['id'] = 'miyoo-flip'
    with case.assertRaises(error):
        manager.install(ident)
    manager.profile['id'] = 'rgds-plus'
    case.assertEqual(manager.runtime(ident), '')
    manager.install(ident)
    directory = Path(manager.runtime(ident))
    case.assertTrue((directory / ident).is_file())
    case.assertFalse((case.root / f'modules/btools-{ident}.sh').exists())
    with case.assertRaises(error):
        manager.launch(ident)
    with suite['a'].lock(manager.directory('locks') / (ident + '.lock'), shared=True):
        with case.assertRaises(error):
            manager.change(ident)
        with case.assertRaises(error):
            manager.install(ident)
    manager.install(ident)
    manager.change(ident, rollback=True)
    case.assertEqual(Path(manager.runtime(ident)), directory)
    (directory / ident).write_text('corrupted')
    with case.assertRaises(error):
        manager.runtime(ident)
    manager.change(ident)
    case.assertEqual(manager.runtime(ident), '')
    print(ident, 'package lifecycle passed')
finally:
    case.doCleanups()
