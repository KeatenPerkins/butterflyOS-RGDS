import json
import runpy
import tempfile
from pathlib import Path
from unittest.mock import patch

source = Path(__file__).resolve().parents[2] / 'overlay/projects/ROCKNIX/packages/misc/butterflyos-pokemon/sources'
panels = runpy.run_path(str(source / 'btools_panels.py'))['panels']
Store = runpy.run_path(str(source / 'butterflyos-bdex.py'))['Store']

with patch.dict('os.environ', clear=True), patch('subprocess.check_output', side_effect=OSError):
    assert panels('single', 'miyoo-flip')[0] == (0, 0, 640, 480)
    assert panels('dual', 'rgds')[1] == (640, 0, 640, 480)
    assert panels('dual', 'rgds-plus')[1] == (1024, 0, 1024, 768)
    outputs = [dict(name=name, active=True, rect=dict(x=0, y=y, width=640, height=480))
               for name, y in [('DSI-1', 480), ('DSI-2', 0)]]
    with patch.object(Path, 'read_text', side_effect=['DSI-2', 'DSI-1']), patch(
            'subprocess.check_output', return_value=json.dumps(outputs)):
        assert panels('dual', 'rgds') == ((0, 0, 640, 480), (0, 480, 640, 480))

with tempfile.TemporaryDirectory() as root:
    path = Path(root) / 'collection.sqlite3'
    with patch('os.replace', side_effect=InterruptedError):
        try:
            Store(root)
        except InterruptedError:
            pass
        else:
            raise AssertionError('interruption was not simulated')
    assert not path.exists()
    for _ in range(2):
        store = Store(root)
        assert store.connection.execute('pragma user_version').fetchone()[0] == 1
        assert store.connection.execute('pragma integrity_check').fetchone()[0] == 'ok'
        store.close()
print('Panel geometry and Bdex interrupted setup, retry and reopen passed')
