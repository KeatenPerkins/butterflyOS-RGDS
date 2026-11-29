# SPDX-License-Identifier: GPL-2.0-or-later
"""The RG DS Plus Nintendo DS link modes. BananaDS handles the LAN session."""
import importlib.util
import ipaddress
import os
from pathlib import Path
import select
import socket
import stat
import struct
import subprocess
import tempfile
import time

EXECUTABLE = Path('/usr/libexec/bslap/bananads')
SUPPORTED_ROMS = {
    b'ADAE': ('dp', '726b2c6b0bdca37bf68881542cf7d1c26f0f8579ae1585491b0c73bc1d3fc63e'),
    b'APAE': ('dp', '7c8fbfe3b4b87f02bb9a962d1bb5a1332b38508c620b26749693bbba29c16c0c'),
    b'CPUE': ('platinum', 'fbce4c4def0c7797f8dd238a3d7a5e48b4a7e3abd86890ac65f6321cef781bdb'),
    b'IPKE': ('hgss', '86a977f863c87759f4001fdc47182090e0bfd08f52fa7e74d55db705f96bc335'),
    b'IPGE': ('hgss', '94ad298c32bbcc623d042ca20f46cfcaa399a8e814260cc5645dfe5f4c167c17'),
}
GEN5_ROMS = {
    b'IRBO': (21, 'b9979189d299a0231d01c8885c0d054b706976ffc75427ca59d84e0ce1493034'),
    b'IRAO': (20, 'b288bb061fd646894f5059f55cd0a1efb13b4f0cfd3d9e06e9e42a5bd9431ac6'),
    b'IREO': (23, '2e6b2415354aa41471bc7617068dce059a59931bf5c4348a264f8043f297683a'),
    b'IRDO': (22, '3e50aec3db401332175a5d2b5fe2a68ac1a05ec63995dba9d1506b1b51837446'),
}
SOURCES = (Path('/storage/roms/nds'), Path('/storage/games-external/roms/nds'))
BEACON = struct.Struct('<4sII64sBBBB')
INPUT_EVENT = struct.Struct('@llHHi')


def available():
    return os.environ.get('BTOOLS_PLATFORM') == 'rgds-plus' and EXECUTABLE.is_file()


def discover(ui, generation):
    hosts = {}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('', 7063))
        sock.settimeout(0.2)
        deadline = time.monotonic() + 15
        ui.frontend.draw_message(f'FINDING GEN {generation} HOSTS', 'Searching for nearby BananaDS hosts.', 'B Cancel')
        while time.monotonic() < deadline:
            if ui.action() == 'back':
                return None
            try:
                data, (peer, _) = sock.recvfrom(512)
            except socket.timeout:
                continue
            if len(data) != BEACON.size:
                continue
            magic, version, _, label, count, slots, _, _ = BEACON.unpack(data)
            address = ipaddress.IPv4Address(peer)
            if magic != b'LAND' or version != 1 or not 0 < count < slots <= 16:
                continue
            if address.is_unspecified or address.is_loopback or address.is_multicast:
                continue
            name = label.split(b'\0', 1)[0].decode('utf-8', 'replace')
            is_gen5 = name.startswith('Bslap G5 ')
            if is_gen5 != (generation == 5):
                continue
            hosts[peer] = ''.join(c for c in name if c.isprintable()) or 'DS link host'
            deadline = min(deadline, time.monotonic() + 1)
    return sorted(hosts.items())


def validate_save(data, family):
    gen5 = isinstance(family, int)
    generation = 5 if gen5 else 4
    path = Path(__file__).with_name(f'butterflyos-gen{generation}-event.py')
    spec = importlib.util.spec_from_file_location(f'bslap_gen{generation}_save', path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    if gen5:
        if checker.save_version(data) != family:
            raise ValueError('Choose an in-game save from the same Gen 5 title as the ROM.')
        return checker.SAVE_SIZE
    size = checker.SAVE_SIZE
    if len(data) != size and (len(data) != size + checker.DSV_FOOTER_SIZE or
                              not data.endswith(checker.DSV_MAGIC)):
        raise ValueError('Choose a valid Gen 4 in-game save.')
    _, general, storage, storage_size, footer, _, language = checker.FORMATS[family]
    start = checker.active_block(data, 0, general, 0, footer)
    checker.active_block(data, storage, storage_size, 1, footer)
    if data[start + language] != 2:
        raise ValueError('This test build requires an English Gen 4 save.')
    return size


def prepare(ui, root, digest, role, generation=4):
    roms = GEN5_ROMS if generation == 5 else SUPPORTED_ROMS
    peer = None
    if role == 'join':
        hosts = discover(ui, generation)
        if hosts is None:
            return None
        if not hosts:
            ui.message(f'NO GEN {generation} HOST FOUND', f'Start a Gen {generation} host on the other device and check that both devices are on the same network.')
            return None
        selected = ui.menu(f'JOIN GEN {generation}', [(label, address) for address, label in hosts])
        if selected is None:
            return None
        peer = hosts[selected][0]

    ui.frontend.draw_message(f'CHECKING GEN {generation}', f'Looking for supported English Gen {generation} ROMs.', 'Please wait')
    games = []
    for directory in SOURCES:
        for rom in sorted(directory.rglob('*')):
            if rom.suffix.lower() != '.nds' or not rom.is_file():
                continue
            try:
                with rom.open('rb') as stream:
                    stream.seek(12)
                    supported = roms.get(stream.read(4))
                if supported and digest(rom) == supported[1]:
                    games.append((rom, directory, supported[0]))
            except OSError:
                continue
    if not games:
        ui.message(f'GEN {generation} ROM NEEDED',
                   'Use a supported English .nds file for this generation.')
        return None
    selected = ui.menu(f'CHOOSE GEN {generation} GAME', [(rom.stem, str(rom.parent)) for rom, _, _ in games])
    if selected is None:
        return None
    rom, directory, family = games[selected]
    saves = []
    for parent in dict.fromkeys((rom.parent, directory)):
        for candidate in sorted(parent.iterdir()):
            if (candidate.stem.casefold() != rom.stem.casefold() or
                    candidate.suffix.lower() not in ('.dsv', '.sav', '.srm') or
                    not candidate.is_file()):
                continue
            try:
                original = candidate.read_bytes()
                size = validate_save(original, family)
            except (OSError, ValueError):
                continue
            saves.append((candidate, original, size))
    if not saves:
        ui.message(f'GEN {generation} SAVE NEEDED',
                   'Save in-game once and use a valid English .sav, .dsv or .srm matching the ROM filename.')
        return None
    selected = ui.menu(f'CHOOSE GEN {generation} SAVE', [(save.name, str(save.parent)) for save, _, _ in saves])
    if selected is None:
        return None
    save, original, size = saves[selected]
    sessions = root / 'sessions'
    sessions.mkdir(parents=True, exist_ok=True)
    session = Path(tempfile.mkdtemp(prefix=f'gen{generation}-', dir=sessions))
    (session / ('before' + save.suffix)).write_bytes(original)
    (session / (rom.stem + '.sav')).write_bytes(original[:size])
    return session, rom, save, original, peer, family


def wait_for_game(process):
    controller = None
    for device in sorted(Path('/sys/class/input').glob('event*')):
        try:
            target = (device / 'device').resolve(strict=True)
            name = (target / 'name').read_text().strip()
        except OSError:
            continue
        if '/virtual/' in str(target) and (name.endswith('DualSense Wireless Controller')
                                            or name == 'InputPlumber GameController'):
            controller = Path('/dev/input') / device.name
            break
    if controller is None:
        return process.wait()

    with controller.open('rb', buffering=0) as stream:
        held = False
        prior = None
        while process.poll() is None:
            if not select.select([stream], [], [], 0.25)[0]:
                continue
            event = stream.read(INPUT_EVENT.size)
            if len(event) != INPUT_EVENT.size:
                break
            _, _, kind, code, value = INPUT_EVENT.unpack(event)
            if kind != 1:
                continue
            if code == 316 and value in (0, 1):
                held, prior = value == 1, None
            elif code == 315 and value == 1 and held:
                now = time.monotonic()
                if prior is not None and now - prior <= 2:
                    print('Bslap: M + Start + Start', flush=True)
                    process.terminate()
                    return process.wait(timeout=10)
                prior = now
    return process.wait()


def play(prepared):
    session, rom, save, original, peer, family = prepared
    working = session / (rom.stem + '.sav')
    generation = 5 if isinstance(family, int) else 4
    name = (f'Bslap G{generation} ' + socket.gethostname())[:31]
    network = 'join:' + peer if peer else 'host'
    env = dict(os.environ, SDL_VIDEODRIVER='wayland', XDG_CONFIG_HOME=str(session))
    args = [str(EXECUTABLE), '--frontend', 'sdl',
            '--set', 'save.dir=' + str(session),
            '--set', 'resume.on_start=off', '--set', 'resume.on_quit=off',
            '--set', 'wifi.local=' + network, '--set', 'wifi.local_players=2',
            '--set', 'wifi.dns=off', '--set', 'firmware.nickname=' + name,
            '--set', 'render.scale=1', '--set', 'mic.source=off',
            '--set', 'sdl.fullscreen=on', '--set', 'sdl.dual=on', str(rom)]
    with (session / 'bananads.log').open('w') as log:
        with subprocess.Popen(args, cwd=session, env=env,
                              stdout=log, stderr=subprocess.STDOUT) as process:
            try:
                status = wait_for_game(process)
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
    session_log = (session / 'bananads.log').read_text(errors='replace')
    if 'local wireless ' + network + ': ready' not in session_log:
        raise ValueError('BananaDS could not start the LAN session. Log: ' + str(session))
    if status:
        raise ValueError('BananaDS ended with an error. The original save is unchanged. Log: ' + str(session))
    updated = working.read_bytes()
    size = validate_save(updated, family)
    if updated == original[:size]:
        return
    if save.read_bytes() != original:
        raise ValueError('The original save changed while playing. The session copy was kept at ' + str(working))
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=save.parent, prefix='.bslap-save-', delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(updated + original[size:])
            stream.flush()
            os.fsync(stream.fileno())
            os.fchmod(stream.fileno(), stat.S_IMODE(save.stat().st_mode))
        temporary.replace(save)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
