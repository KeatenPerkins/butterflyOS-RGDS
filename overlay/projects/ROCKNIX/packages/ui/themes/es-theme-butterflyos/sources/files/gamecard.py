# SPDX-License-Identifier: GPL-2.0-only
"""Format the RG DS Plus second-slot card after verifying its physical identity."""
import fcntl
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

EXTERNAL = '/storage/games-external'
BLOCKS = Path('/sys/class/block')


def run(*args):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, check=False)
    if result.returncode:
        raise ValueError(f'{args[0]} failed. {result.stdout.strip()}')
    return result.stdout


def mounts():
    return [line.split() for line in Path('/proc/self/mountinfo').read_text().splitlines()]


def card():
    model = Path('/sys/firmware/devicetree/base/compatible').read_bytes().split(b'\0')
    if b'anbernic,rg-ds-plus' not in model:
        raise ValueError('This formatter is for the RG DS Plus.')
    primary = []
    active = mounts()
    for mount in ('/flash', '/storage'):
        sources = [row[row.index('-') + 2] for row in active if row[4] == mount]
        source = sources[0] if len(sources) == 1 else ''
        match = re.fullmatch(r'/dev/(mmcblk[0-9]+)p[0-9]+', source)
        if not match:
            raise ValueError('Could not identify the ButterflyOS card.')
        primary.append(match[1])
    if primary[0] != primary[1]:
        raise ValueError('The boot and storage volumes are on different devices.')
    os_card = (BLOCKS / primary[0] / 'device').resolve(strict=True)
    if 'mmc1' not in os_card.parts:
        raise ValueError('ButterflyOS must be running from the first SD slot.')

    candidates = []
    for block in BLOCKS.glob('mmcblk*'):
        if not re.fullmatch(r'mmcblk[0-9]+', block.name) or block.name in primary:
            continue
        device = (block / 'device').resolve(strict=True)
        if 'mmc2' in device.parts and (device / 'type').read_text().strip() == 'SD':
            candidates.append((block.name, (device / 'cid').read_text().strip(),
                               (block / 'size').read_text().strip()))
    if len(candidates) != 1 or not candidates[0][1]:
        raise ValueError('No second SD card found. Insert a card in slot 2 and reopen the tool.')
    return candidates[0]


def format_card(expected):
    with open('/run/butterflyos-format-card.lock', 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for command in ('parted', 'mkfs.exfat', 'fsck.exfat', 'mount', 'umount', 'udevadm'):
            if not shutil.which(command):
                raise ValueError(f'Required formatter command missing: {command}')
        if card() != expected:
            raise ValueError('The second card changed. Reopen the tool and confirm again.')
        name = expected[0]
        disk = f'/dev/{name}'
        members = [BLOCKS / name, *BLOCKS.glob(f'{name}p*')]
        numbers = {(member / 'dev').read_text().strip() for member in members}
        active = mounts()
        if any((row[2] in numbers and row[4] != EXTERNAL) or
               (row[row.index('-') + 1] == 'overlay' and
                EXTERNAL in row[row.index('-') + 3]) for row in active):
            raise ValueError('The second card is in use. Close games and transfers and try again.')
        if any(row[2] in numbers and row[4] == EXTERNAL for row in active):
            run('umount', EXTERNAL)
        if card() != expected or any(row[2] in numbers for row in mounts()):
            raise ValueError('The second card changed or is still mounted.')
        run('parted', '-s', disk, 'mklabel', 'gpt', 'mkpart', 'primary', '1MiB', '100%')
        run('udevadm', 'settle', '--timeout=10')
        partition = Path(f'{disk}p1')
        for _ in range(30):
            if partition.is_block_device():
                break
            time.sleep(.1)
        if card() != expected or not partition.is_block_device():
            raise ValueError('The new partition was not found. Reopen the tool before retrying.')
        if (BLOCKS / partition.name / 'dev').read_text().strip() in {row[2] for row in mounts()}:
            raise ValueError('The new partition was mounted by another service. Restart before retrying.')
        run('mkfs.exfat', '-n', 'BUTTERFLY', str(partition))
        run('fsck.exfat', '-n', str(partition))
        with tempfile.TemporaryDirectory(prefix='butterfly-card-', dir='/run') as work:
            run('mount', '-t', 'exfat', str(partition), work)
            try:
                for folder in ('bios', 'dreamcast', 'gb', 'gba', 'gbc', 'music', 'n64',
                               'nds', 'nes', 'psp', 'psx', 'saturn', 'savestates', 'snes', 'videos'):
                    (Path(work) / 'roms' / folder).mkdir(parents=True)
            finally:
                run('umount', work)
        return 'Card ready. Restart ButterflyOS to load the new game card.'
