"""Run the built installer against the signed preview artifacts without touching storage."""
import hashlib, json, runpy, sys, tempfile
from pathlib import Path

root, feed = map(Path, sys.argv[1:])
config = json.loads((root/'usr/share/butterflyos/apps/config.json').read_text())
url = config['catalog_url']
assert url.startswith('https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/download/')
assert config['profile']['id'] == 'rgds' and not config.get('local_test')
base = url.rsplit('/', 1)[0]
Manager = runpy.run_path(str(root/'usr/bin/btools'))['Manager']
with tempfile.TemporaryDirectory() as tmp:
    profile = dict(config['profile'], tools_directory=str(Path(tmp)/'modules'))
    manager = Manager(Path(tmp)/'apps', profile, root/config['public_key'].lstrip('/'))
    def fetch(remote, target, limit, expected=None):
        name = remote.rsplit('/', 1)[-1]
        assert remote == base+'/'+name
        data = (feed/name).read_bytes()
        assert len(data) <= limit and (expected is None or hashlib.sha256(data).hexdigest() == expected)
        target.write_bytes(data)
        return len(data)
    manager.fetch = fetch
    manager.refresh(url)
    apps = json.loads((feed/'catalog.json').read_text())['apps']
    assert len({app['id'] for app in apps}) == 10
    for app in apps:
        ident = app['id']
        manager.install(ident)
        path, _ = manager.verify(ident, manager.state()['apps'][ident]['current'])
        if ident in ('peel', 'bananads'):
            assert manager.runtime(ident) == str(path)
        manager.change(ident)
        if ident in ('peel', 'bananads'):
            assert not manager.runtime(ident)
        print(ident, 'OK')
