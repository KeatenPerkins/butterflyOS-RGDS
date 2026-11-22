#!/usr/bin/env python3
"""Exercise real SD-card boundaries using only uniquely named disposable fixtures."""
import argparse
import importlib.util
import os
from pathlib import Path
import shutil
import time
import uuid


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--backend', type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('backup', args.backend)
    backup = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(backup)
    first, second = backup.card_info(backup.OS_CARD), backup.card_info(backup.GAME_CARD)
    backup.check_pair(first, second)
    token = uuid.uuid4().hex
    backup.BACKUPS = '.butterflyos-backup-test-' + token
    fixtures = []
    cleanup = []
    def write(path, data):
        path.write_bytes(data)
        timestamp = time.time() - backup.QUIET_SECONDS - 10
        os.utime(path, (timestamp, timestamp))
    def versions(source, destination, path):
        relative = path.relative_to(source['roms'])
        return sorted((destination['path'] / backup.BACKUPS / source['uuid'] / relative).glob('*.backup'))
    try:
        for card in (first, second):
            folder = card['roms'] / ('.butterflyos-save-fixture-' + token)
            folder.mkdir()
            fixtures.append(folder)
            cleanup += [(folder, card), (card['path'] / backup.BACKUPS, card)]
        a, b = (folder / 'Same Game.srm' for folder in fixtures)
        write(a, b'OS-card fixture progress')
        write(b, b'Second-card fixture progress')
        assert backup.snapshot(a, first, second) == 'copied'
        assert backup.snapshot(b, second, first) == 'copied'
        assert versions(first, second, a)[-1].read_bytes() == a.read_bytes()
        assert versions(second, first, b)[-1].read_bytes() == b.read_bytes()
        assert a.read_bytes() != b.read_bytes()
        print('PASS: both directions verified; matching game names kept separate')
        assert backup.snapshot(a, first, second) == 'unchanged'
        print('PASS: unchanged save produced no extra version')
        for i in range(7):
            write(a, ('Changed fixture %d' % i).encode())
            assert backup.snapshot(a, first, second) == 'copied'
        saved = versions(first, second, a)
        assert len(saved) == 5 and saved[-1].read_bytes() == a.read_bytes()
        print('PASS: latest five versions retained and verified')
        ds = fixtures[0] / 'DS Game.dsv'
        write(ds, b'Disposable DS save fixture')
        assert ds in list(backup.candidates(fixtures[0]))
        assert backup.snapshot(ds, first, second) == 'copied'
        assert versions(first, second, ds)[-1].read_bytes() == ds.read_bytes()
        print('PASS: DS ordinary-save extension included')
        assert b.read_bytes() == b'Second-card fixture progress'
        print('PASS: originals unchanged by backup operations')
    finally:
        for path, card in cleanup:
            if path.name.startswith(('.butterflyos-save-fixture-', '.butterflyos-backup-test-')):
                if path.exists() and card['path'].stat().st_dev == card['device']:
                    shutil.rmtree(path)
        print('Disposable fixtures removed; production enable setting unchanged')


if __name__ == '__main__':
    main()
