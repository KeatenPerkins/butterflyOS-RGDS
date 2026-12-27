# SPDX-License-Identifier: GPL-2.0-or-later
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools/btools'
sys.path[:0] = [str(TOOLS), str(TOOLS / 'drawing')]
from canvas import Canvas, HEIGHT, PAPER, PITCH, PNG_MAGIC, WIDTH
from prepare_drawing import pack

source = ROOT / 'overlay/projects/ROCKNIX/packages/misc/butterflyos-apps/sources/btools.py'
spec = importlib.util.spec_from_file_location('drawing_test_installer', source)
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class DrawingTest(unittest.TestCase):
    def test_interpolated_stroke_undo_and_png_save(self):
        canvas = Canvas()
        color = bytes((7, 19, 43, 255))
        canvas.checkpoint()
        canvas.stroke((0, 0), (WIDTH - 1, HEIGHT - 1), 2, color)
        self.assertTrue(canvas.dirty)
        self.assertEqual(canvas.pixels[:4], color)
        self.assertEqual(canvas.pixels[-4:], color)
        self.assertEqual(canvas.pixels[PITCH - 4:PITCH], PAPER)
        with tempfile.TemporaryDirectory() as temporary:
            path = canvas.save(Path(temporary))
            self.assertNotEqual(path, canvas.save(Path(temporary)))
            self.assertFalse(canvas.dirty)
            data = path.read_bytes()
            self.assertEqual(data[:8], PNG_MAGIC)
            self.assertEqual(struct.unpack('>II', data[16:24]), (WIDTH, HEIGHT))
            size = struct.unpack('>I', data[33:37])[0]
            self.assertEqual(data[37:41], b'IDAT')
            decoded = zlib.decompress(data[41:41 + size])
            self.assertEqual(len(decoded), (PITCH + 1) * HEIGHT)
            self.assertEqual(decoded[-4:], color)
        canvas.undo()
        self.assertEqual(canvas.pixels, PAPER * (WIDTH * HEIGHT))

    def test_catalog_install_and_removal_keep_saved_art(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            assets = root / 'assets'
            bundle = pack('0.1.0', assets)
            key, public = root / 'test-key.pem', root / 'public.pem'
            subprocess.run(['openssl', 'genpkey', '-algorithm', 'ED25519', '-out', str(key)], check=True)
            subprocess.run(['openssl', 'pkey', '-in', str(key), '-pubout', '-out', str(public)], check=True)
            subprocess.run([sys.executable, str(TOOLS / 'catalog.py'), '--packages', str(assets),
                            '--base-url', 'https://example.org/drawing', '--sequence', '1',
                            '--key', str(key), '--output', str(assets / 'catalog.json')], check=True)
            profile = dict(api=1, id='rgds-plus', arch='aarch64', layout='dual',
                           features=['python3', 'sdl2', 'rocknix-storage-v1'],
                           tools_directory=str(root / 'modules'))
            manager = installer.Manager(root / 'apps', profile, public)

            def fetch(url, target, limit, expected=None):
                data = (assets / url.rsplit('/', 1)[-1]).read_bytes()
                self.assertLessEqual(len(data), limit)
                if expected:
                    self.assertEqual(installer.file_digest(assets / url.rsplit('/', 1)[-1]), expected)
                target.write_bytes(data)
                return len(data)

            with patch.object(manager, 'fetch', side_effect=fetch):
                manager.refresh('https://example.org/drawing/catalog.json')
                manager.install('drawing')
            state = manager.state()['apps']['drawing']['current']
            package, manifest = manager.verify('drawing', state)
            self.assertTrue((package / manifest['entry']).is_file())
            self.assertTrue((root / 'modules/btools-drawing.sh').is_file())
            self.assertTrue((root / 'modules/images/btools-drawing.png').is_file())
            self.assertEqual(json.loads(bundle.with_suffix('.metadata.json').read_text())['name'], 'Bdraw')
            flip = installer.Manager(root / 'flip-apps', dict(profile, id='miyoo-flip'), public)
            with self.assertRaises(installer.AppError):
                flip.variant(manager.catalog()['apps'][0])
            saved = Canvas().save(root / 'media/Drawings')
            manager.change('drawing')
            self.assertTrue(saved.is_file())
            self.assertFalse((root / 'modules/btools-drawing.sh').exists())


if __name__ == '__main__':
    unittest.main()
