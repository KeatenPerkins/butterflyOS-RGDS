#!/usr/bin/env python3
import importlib.machinery
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / 'overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos/sources/butterflyos-menu-hotkey'
loader = importlib.machinery.SourceFileLoader('menu_hotkey', str(HELPER))
spec = importlib.util.spec_from_loader(loader.name, loader)
module = importlib.util.module_from_spec(spec)
loader.exec_module(module)


class HotkeyTests(unittest.TestCase):
    def test_menu_on_release_only(self):
        keys = module.Hotkeys(316)
        self.assertIsNone(keys.event(1, 316, 1))
        self.assertEqual(keys.event(1, 316, 0), 'MENU_TOGGLE')

    def test_builtin_chords_do_not_open_menu(self):
        for code, action in ((311, 'SAVE_STATE'), (310, 'LOAD_STATE'),
                             (313, 'FAST_FORWARD'), (314, 'SWAP_SCREENS')):
            keys = module.Hotkeys(316, ds=True)
            keys.event(1, 316, 1)
            self.assertEqual(keys.event(1, code, 1), action)
            self.assertIsNone(keys.event(1, code, 2))
            self.assertIsNone(keys.event(1, 316, 0))

    def test_bluetooth_saved_menu_and_triggers(self):
        keys = module.Hotkeys(139, legacy=True, thresholds={5: (-16000, 16000)})
        keys.event(1, 139, 1)
        self.assertEqual(keys.event(1, 309, 1), 'SAVE_STATE')
        self.assertEqual(keys.event(3, 5, 32000), 'FAST_FORWARD')
        self.assertIsNone(keys.event(3, 5, 32000))
        self.assertIsNone(keys.event(3, 5, -32000))
        self.assertIsNone(keys.event(1, 139, 0))

    def test_exit_requires_two_start_presses(self):
        for menu, start, legacy in ((316, 315, False), (139, 311, True)):
            keys = module.Hotkeys(menu, legacy=legacy)
            keys.event(1, menu, 1)
            self.assertIsNone(keys.event(1, start, 1, now=10))
            self.assertIsNone(keys.event(1, start, 0, now=10.1))
            self.assertEqual(keys.event(1, start, 1, now=11), 'QUIT')
            self.assertIsNone(keys.event(1, menu, 0))


if __name__ == '__main__':
    unittest.main()
