#!/usr/bin/env python3
"""No-build Easy navigation contract tests and an explicit Python UI model.

These do not execute C++ or validate rendering. If the patched ES source exists,
apply the overlay to disposable copies (never the built source) and check the
real list/grid folder-stack APIs used by the patch.
"""
from dataclasses import dataclass, field
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / 'overlay/projects/ROCKNIX/packages/ui/emulationstation/patches/160-butterflyos-easy-return-navigation.patch'
TEXT = PATCH.read_text()
ADDED = '\n'.join(line[1:] for line in TEXT.splitlines()
                  if line.startswith('+') and not line.startswith('+++'))
VERSION = 'easy-return-v1'
LIMIT = 16384


def valid(value):
    return (bool(value) and len(value.encode()) <= 4096 and
            not any(ord(char) < 32 or ord(char) == 127 for char in value))


def decode(data):
    """Model the bounded, four-line C++ state parser (not executable C++)."""
    if not 0 < len(data) <= LIMIT or not data.endswith(b'\n'):
        return None
    try:
        lines = data.decode().split('\n')
    except UnicodeDecodeError:
        return None
    if len(lines) != 5 or lines[0] != VERSION or lines[-1] != '':
        return None
    values = lines[1:4]
    if not all(map(valid, values)) or not values[-1].startswith('/'):
        return None
    return tuple(values)


@dataclass
class Game:
    path: str
    source: str = 'dreamcast'
    exists: bool = True
    visible: bool = True


@dataclass
class Folder:
    path: str
    children: list = field(default_factory=list)
    visible: bool = True


def displayed_path(folder, target, stack=()):
    visible = [child for child in folder.children if child.visible]
    if target in visible:
        return stack
    for child in visible:
        if isinstance(child, Folder):
            found = displayed_path(child, target, stack + (child,))
            if found is not None:
                return found
    return None


class NavigationModel:
    def __init__(self, directory, source='dreamcast', emulator='easycast'):
        self.pending = directory / 'return.pending'
        self.state = directory / 'return.state'
        self.source = source
        self.emulator = emulator
        self.rom = Game('/storage/roms/' + source + '/Selected game.chd', source)
        self.console = Folder('/storage/roms/' + source, [self.rom])
        self.games = Folder('/games', [self.console])
        self.systems = {'games': (self.games, True, False)}
        self.preferences = {'LastSystem': 'tools', 'StartupSystem': 'home',
                            'StartupOnGameList': False}
        self.location = ('normal-startup',)

    def capture(self, emulator=None, source=None, netplay='disabled',
                system='games', folder=None, selected=None):
        self.pending.unlink(missing_ok=True)
        emulator = self.emulator if emulator is None else emulator
        source = self.source if source is None else source
        if (source, emulator) not in {('dreamcast', 'easycast'), ('psp', 'easypsp'), ('3ds', 'butterfly3ds')} or netplay == 'client':
            return
        values = (system, folder or self.console.path, selected or self.rom.path)
        if all(map(valid, values)) and values[-1].startswith('/'):
            self.pending.write_text(VERSION + '\n' + '\n'.join(values) + '\n')

    def promote(self):
        # The shell MUST do this before async systemd-run, not inside the service.
        if self.pending.exists():
            os.replace(self.pending, self.state)

    def launch_returned(self):
        self.pending.unlink(missing_ok=True)  # Never erase an armed state.

    def restore(self):
        if not self.state.exists():
            return False
        data = self.state.read_bytes()
        self.state.unlink()  # Consume before parsing or looking up the ROM.
        values = decode(data)
        if values is None:
            return False
        system, folder, path = values
        if system not in self.systems:
            return False
        root, visible, group_child = self.systems[system]
        if not visible or group_child or path != self.rom.path:
            return False
        if self.rom.source not in {'dreamcast', 'psp', '3ds'} or not self.rom.exists:
            return False
        stack = displayed_path(root, self.rom)
        if stack is None or (stack[-1].path if stack else root.path) != folder:
            return False
        self.location = (system, tuple(item.path for item in stack), self.rom.path)
        return True


class NavigationBehaviorTests(unittest.TestCase):
    source = 'dreamcast'
    emulator = 'easycast'

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.nav = NavigationModel(Path(self.temp.name), self.source, self.emulator)

    def arm(self, **kwargs):
        self.nav.capture(**kwargs)
        self.nav.promote()
        self.nav.launch_returned()

    def test_group_folder_and_rom_restored_once_without_preferences(self):
        before = dict(self.nav.preferences)
        self.arm()
        self.assertTrue(self.nav.state.exists())
        self.assertTrue(self.nav.restore())
        self.assertEqual(self.nav.location, ('games', (self.nav.console.path,), self.nav.rom.path))
        self.assertFalse(self.nav.restore())
        self.assertEqual(self.nav.preferences, before)

    def test_nested_rom_restores_back_stack(self):
        subfolder = Folder(self.nav.console.path + '/RPG', [self.nav.rom])
        self.nav.console.children = [subfolder]
        self.arm(folder=subfolder.path)
        self.assertTrue(self.nav.restore())
        self.assertEqual(self.nav.location[1], (self.nav.console.path, subfolder.path))

    def test_ungrouped_system_root(self):
        self.nav.systems[self.source] = (self.nav.console, True, False)
        self.arm(system=self.source)
        self.assertTrue(self.nav.restore())
        self.assertEqual(self.nav.location[:2], (self.source, ()))

    def test_non_easy_emulators_mismatched_pairs_and_netplay_never_arm(self):
        for kwargs in ({'emulator': 'retroarch'}, {'emulator': 'flycast'},
                       {'emulator': 'ppsspp', 'source': 'psp'},
                       {'emulator': 'easypsp', 'source': 'dreamcast'},
                       {'emulator': 'easycast', 'source': 'psp'},
                       {'source': '3ds', 'emulator': 'azahar'},
                       {'source': 'naomi'}, {'netplay': 'client'}):
            with self.subTest(kwargs=kwargs):
                self.arm(**kwargs)
                self.assertFalse(self.nav.restore())

    def test_missing_runtime_fallback_only_leaves_unarmed_candidate(self):
        self.nav.capture()
        self.nav.launch_returned()
        self.assertFalse(self.nav.pending.exists())
        self.assertFalse(self.nav.restore())

    def test_failed_submission_cleanup_and_missing_state(self):
        self.arm()
        self.nav.state.unlink()  # start's failed systemd-run cleanup.
        self.assertFalse(self.nav.restore())

    def test_deleted_rom_falls_back_and_consumes(self):
        self.arm()
        self.nav.rom.exists = False
        self.assertFalse(self.nav.restore())
        self.assertFalse(self.nav.state.exists())
        self.nav.rom.exists = True
        self.assertFalse(self.nav.restore())

    def test_changed_group_or_folder_falls_back(self):
        self.arm(folder=self.nav.console.path + '/deleted')
        self.assertFalse(self.nav.restore())
        self.arm(system='removed-group')
        self.assertFalse(self.nav.restore())

    def test_hidden_or_child_system_and_filtered_rom_fall_back(self):
        for visible, group_child in [(False, False), (True, True)]:
            self.nav.systems['games'] = (self.nav.games, visible, group_child)
            self.arm()
            self.assertFalse(self.nav.restore())
        self.nav.systems['games'] = (self.nav.games, True, False)
        self.nav.rom.visible = False
        self.arm()
        self.assertFalse(self.nav.restore())

    def test_paths_with_spaces_quotes_and_unicode_are_literal(self):
        self.nav.rom.path = self.nav.console.path + '/ソニック "special";$(false).chd'
        self.arm()
        self.assertTrue(self.nav.restore())
        self.assertEqual(self.nav.location[-1], self.nav.rom.path)

    def test_malformed_state_is_consumed_and_falls_back(self):
        good = (VERSION + '\ngames\n' + self.nav.console.path + '\n' + self.nav.rom.path + '\n').encode()
        malformed = [b'', good[:-1], good + b'extra\n', good.replace(b'v1', b'v2'),
                     good.replace(b'games', b''), good.replace(b'games', b'games\x00'),
                     good.replace(b'games', b'games\r'), good.replace(b'games', b'g' * 4097),
                     good.replace(self.nav.rom.path.encode(), b'relative.chd'), b'x' * (LIMIT + 1)]
        for data in malformed:
            with self.subTest(data=data[:60]):
                self.nav.state.write_bytes(data)
                self.assertFalse(self.nav.restore())
                self.assertFalse(self.nav.state.exists())


class EasyPSPNavigationBehaviorTests(NavigationBehaviorTests):
    source = 'psp'
    emulator = 'easypsp'


class Butterfly3DSNavigationBehaviorTests(NavigationBehaviorTests):
    source = '3ds'
    emulator = 'butterfly3ds'


class OverlayContractTests(unittest.TestCase):
    def test_snapshot_before_launch_pending_only_cleanup_after(self):
        self.assertLess(TEXT.index('+\tsaveEasyReturn(game, options);'),
                        TEXT.index('+\tconst bool launched = game->launchGame'))
        self.assertIn('::unlink(easyPending); // Never remove state', ADDED)
        capture = ADDED.split('void ViewController::saveEasyReturn(', 1)[1].split(
            'bool ViewController::restoreEasyReturn()', 1)[0]
        self.assertIn('sourceName == "dreamcast" && emulator == "easycast"', capture)
        self.assertIn('sourceName == "psp" && emulator == "easypsp"', capture)
        self.assertIn('!easyLaunch', capture)
        self.assertIn('options.netPlayMode == CLIENT', capture)
        self.assertIn('simple->getCurrentFolder()', capture)
        self.assertNotIn('cursor->getParent()', capture)

    def test_one_shot_precedes_preferences_and_validates_real_tree(self):
        self.assertRegex(TEXT, r'void ViewController::goToStart\(bool forceImmediate\)\n \{\n\+\tif \(restoreEasyReturn\(\)\)')
        for setting in ('LastSystem', 'StartupSystem', 'StartupOnGameList'):
            self.assertNotIn(setting, ADDED)
        restore = ADDED.split('bool ViewController::restoreEasyReturn()', 1)[1]
        self.assertIn('consumeEasyState(data)', restore)
        self.assertIn('root->FindByPath(gamePath)', restore)
        self.assertIn('getSystemName() != "dreamcast" &&', restore)
        self.assertIn('getSystemName() != "psp"', restore)
        self.assertIn('system->setUIModeFilters()', restore)
        self.assertIn('findChildrenListToDisplayAtCursor(game, stack)', restore)
        self.assertIn('stack.top()->getPath()) != folderPath', restore)
        self.assertIn('Utils::FileSystem::exists(game->getSourceFileData()->getPath())', restore)
        self.assertLess(restore.index('goToSystemView(system, true)'), restore.index('goToGameList(system, true)'))

    def test_state_io_bounded_atomic_and_no_shell_evaluation(self):
        for expected in ('O_EXCL | O_CLOEXEC | O_NOFOLLOW, 0600',
                         '::rename(temporary.c_str(), easyPending)',
                         'O_NOFOLLOW | O_NONBLOCK', '!S_ISREG(info.st_mode)',
                         'data.size() + count > easyMaxState',
                         'value.size() <= 4096', 'input.peek()', "data.back() != '\\n'"):
            self.assertIn(expected, ADDED)
        consume = ADDED.split('bool consumeEasyState(', 1)[1].split('\n}\n}', 1)[0]
        self.assertLess(consume.index('::unlink(easyState)'), consume.index('::read('))
        self.assertNotIn('system(', ADDED)
        self.assertIn('/run/butterflyos-easy-return.pending', ADDED)
        self.assertIn('/run/butterflyos-easy-return.state', ADDED)

    def test_patch_applies_to_disposable_source_and_cursor_apis_exist(self):
        candidates = sorted((ROOT / 'source/rocknix/build.ROCKNIX-RK3566.aarch64/build').glob(
            'emulationstation-*/es-app/src/views/ViewController.cpp'))
        if not candidates:
            self.skipTest('Built ES source unavailable; contract/model checks still run')
        source = candidates[0].parents[3]
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ('es-app/src/views/ViewController.cpp', 'es-app/src/views/ViewController.h'):
                destination = target / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source / name, destination)
            # No compiler, make, build helper or change to the built source.
            # Strip the previously built patch on disposable sources before testing the new one.
            cpp = target / 'es-app/src/views/ViewController.cpp'
            if 'void ViewController::saveEasyReturn(' in cpp.read_text():
                prior = PATCH
                if 'sourceName == "3ds" && emulator == "butterfly3ds"' not in cpp.read_text():
                    prior = target / 'previous.patch'
                    prior.write_text(TEXT.replace('+107,163', '+107,161').replace('+635,16', '+633,16')
                        .replace(' ||\n+\t\t(sourceName == "3ds" && emulator == "butterfly3ds");', ';')
                        .replace(' &&\n+\t\t game->getSourceFileData()->getSystemName() != "3ds")', ')'))
                subprocess.run(['patch','--batch','--fuzz=0','-R','-p1','-i',str(prior)],cwd=target,check=True)
            result = subprocess.run(['patch', '--batch', '--fuzz=0', '-p1', '-i', str(PATCH)],
                                    cwd=target, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotRegex(result.stdout, r'offset|fuzz')
        for name in ('BasicGameListView.cpp', 'GridGameListView.cpp'):
            text = (source / 'es-app/src/views/gamelist' / name).read_text()
            self.assertIn('mRoot->findChildrenListToDisplayAtCursor(cursor, stack)', text)
            self.assertIn('mCursorStack = stack;', text)


if __name__ == '__main__':
    unittest.main()
