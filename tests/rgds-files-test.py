#!/usr/bin/env python3
import sys
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos/sources/files'))
from fileops import Cancelled, Files


class FileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source, self.dest = self.root / 'source', self.root / 'dest'
        self.source.mkdir(); self.dest.mkdir()
        self.ops = Files([('Test card', self.root)])
        (self.source / 'game.sav').write_bytes(b'important save')

    def test_copy_and_keep_both(self):
        self.ops.paste(self.source / 'game.sav', self.dest)
        self.ops.paste(self.source / 'game.sav', self.dest)
        self.assertEqual((self.dest / 'game.sav').read_bytes(), b'important save')
        self.assertEqual((self.dest / 'game (2).sav').read_bytes(), b'important save')

    def test_folder_copy(self):
        (self.source / 'nested').mkdir()
        (self.source / 'nested/file').write_text('hello')
        self.ops.paste(self.source, self.dest)
        self.assertEqual((self.dest / 'source/nested/file').read_text(), 'hello')

    def test_move_and_rename_conflict(self):
        self.ops.paste(self.source / 'game.sav', self.dest, True)
        self.assertFalse((self.source / 'game.sav').exists())
        (self.dest / 'other.sav').write_bytes(b'other')
        with self.assertRaises(FileExistsError):
            self.ops.rename(self.dest / 'game.sav', 'other.sav')
        self.assertEqual((self.dest / 'other.sav').read_bytes(), b'other')
        self.assertTrue((self.dest / 'game.sav').exists())

    def test_trash_restore_keeps_existing(self):
        source = self.source / 'game.sav'
        self.ops.trash(source)
        self.assertFalse(source.exists())
        source.write_bytes(b'new save')
        self.ops.restore()
        self.assertEqual(source.read_bytes(), b'new save')
        self.assertEqual((source.parent / 'game (2).sav').read_bytes(), b'important save')

    def test_root_and_descendant_protection(self):
        with self.assertRaises(ValueError): self.ops.trash(self.root)
        with self.assertRaises(ValueError): self.ops.paste(self.source, self.source)
        with self.assertRaises(ValueError): self.ops.check(self.root.parent)

    def test_links_are_not_followed(self):
        (self.source / 'link').symlink_to('/etc/passwd')
        with self.assertRaises(ValueError): self.ops.paste(self.source, self.dest)
        self.assertEqual(list(self.dest.iterdir()), [])
        self.assertTrue((self.source / 'game.sav').exists())

    def test_cancel_keeps_source_and_cleans_partial(self):
        source = self.source / 'large'
        source.write_bytes(bytes(3 * 1024 * 1024))
        original = self.ops.checkpoint
        def cancel_after_block(*paths):
            if self.ops.bytes: self.ops.cancel.set()
            original(*paths)
        self.ops.checkpoint = cancel_after_block
        with self.assertRaises(Cancelled): self.ops.paste(source, self.dest)
        self.assertEqual(source.stat().st_size, 3 * 1024 * 1024)
        self.assertEqual(list(self.dest.iterdir()), [])

    def test_mkdir_and_name_validation(self):
        self.ops.mkdir(self.dest, 'My saves')
        self.assertTrue((self.dest / 'My saves').is_dir())
        for name in ('../oops', '.hidden', '', 'a/b', 'x\0y'):
            with self.assertRaises(ValueError): self.ops.mkdir(self.dest, name)


if __name__ == '__main__': unittest.main()
