#!/usr/bin/env python3
"""Read-only Linux telemetry sampler. Output only goes to the selected directory.

Battery values are retained exactly as exposed: they are not calibrated power data.
This does not measure emulator FPS or change hardware/power settings.
"""
import argparse
import csv
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import time


def read(path):
    try:
        return Path(path).read_text().strip()
    except (OSError, UnicodeError):
        return ''


def run(command):
    try:
        return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=8, universal_newlines=True).stdout
    except (OSError, subprocess.TimeoutExpired) as error:
        return str(error)


def cpu_ticks():
    line = read('/proc/stat').splitlines()[0].split()[1:9]
    ticks = [int(value) for value in line]
    return sum(ticks), ticks[3] + ticks[4]


def processes():
    result = {}
    for folder in Path('/proc').iterdir():
        if not folder.name.isdigit():
            continue
        stat = read(folder / 'stat')
        try:
            end = stat.rindex(')')
            fields = stat[end + 2:].split()
            result[int(folder.name)] = (stat[stat.index('(') + 1:end],
                                        int(fields[11]) + int(fields[12]), fields[19])
        except (ValueError, IndexError):
            continue
    return result


def discover():
    paths = {'load_average': Path('/proc/loadavg')}
    for folder in Path('/sys/devices/system/cpu/cpufreq').glob('policy*'):
        for attr in ('scaling_cur_freq', 'scaling_governor'):
            paths['cpu_' + folder.name + '_' + attr] = folder / attr
    for folder in Path('/sys/class/devfreq').glob('*'):
        for attr in ('cur_freq', 'governor', 'load'):
            if (folder / attr).exists():
                paths['devfreq_' + folder.name + '_' + attr] = folder / attr
    for folder in Path('/sys/class/thermal').glob('thermal_zone*'):
        paths['thermal_' + folder.name + '_' + read(folder / 'type') + '_millidegrees_c'] = folder / 'temp'
    for folder in Path('/sys/class/power_supply').glob('*'):
        for attr in ('status', 'online', 'capacity', 'voltage_now', 'current_now',
                     'charge_counter', 'charge_now', 'temp'):
            if (folder / attr).exists():
                paths['power_' + folder.name + '_' + attr + '_raw'] = folder / attr
    for folder in Path('/sys/class/backlight').glob('*'):
        for attr in ('brightness', 'actual_brightness', 'max_brightness'):
            if (folder / attr).exists():
                paths['backlight_' + folder.name + '_' + attr] = folder / attr
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label', required=True)
    parser.add_argument('--notes', default='')
    parser.add_argument('--duration', type=int, default=300)
    parser.add_argument('--interval', type=float, default=5)
    parser.add_argument('--output-root', type=Path, default=Path('/tmp/bos-benchmarks'))
    args = parser.parse_args()
    if args.duration < 1 or args.interval < 1:
        parser.error('duration and interval must be at least one second')
    label = re.sub(r'[^a-zA-Z0-9_-]+', '-', args.label).strip('-') or 'session'
    stamp = datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    folder = args.output_root / ('%s-%s-%d' % (stamp, label, os.getpid()))
    folder.mkdir(parents=True, exist_ok=False)
    sensors = discover()
    metadata = {
        'label': args.label, 'notes': args.notes, 'interval_seconds': args.interval,
        'duration_seconds': args.duration, 'uname': list(os.uname()),
        'os_release': read('/etc/os-release'), 'device_model': read('/proc/device-tree/model').replace('\0', ''),
        'sensors': {key: str(path) for key, path in sensors.items()},
        'screens': {p.name: {'status': read(p / 'status'), 'modes': read(p / 'modes')}
                    for p in Path('/sys/class/drm').glob('card*-*')},
        'input_devices': read('/proc/bus/input/devices'),
        'battery_note': 'Raw driver estimates only; do not infer measured watts or capacity from these alone.',
        'fps_note': 'FPS is not measured by this logger.'}
    (folder / 'metadata.json').write_text(json.dumps(metadata, indent=2))
    (folder / 'kernel-before.txt').write_text(run(['dmesg']))
    print(str(folder), flush=True)
    started = time.monotonic()
    previous_cpu = cpu_ticks()
    previous_processes = processes()
    previous_time = started
    hz = os.sysconf('SC_CLK_TCK')
    names = ['elapsed_seconds', 'utc_time', 'cpu_busy_percent', 'mem_available_kib',
             'mem_free_kib', 'swap_free_kib', 'logger_sample_ms'] + sorted(sensors)
    samples = 0
    try:
        with (folder / 'system.csv').open('w', newline='') as system_file, (folder / 'processes.jsonl').open('w') as process_file:
            writer = csv.DictWriter(system_file, fieldnames=names)
            writer.writeheader()
            while time.monotonic() - started <= args.duration:
                sample_started = time.monotonic()
                total, idle = cpu_ticks()
                delta = total - previous_cpu[0]
                row = {'elapsed_seconds': round(sample_started - started, 3),
                       'utc_time': datetime.datetime.utcnow().isoformat() + 'Z',
                       'cpu_busy_percent': round(100 * (1 - (idle - previous_cpu[1]) / delta), 2) if delta else ''}
                mem = {}
                for line in read('/proc/meminfo').splitlines():
                    key, value = line.split(':', 1)
                    mem[key] = value.strip().split()[0]
                row.update(mem_available_kib=mem.get('MemAvailable', ''),
                           mem_free_kib=mem.get('MemFree', ''), swap_free_kib=mem.get('SwapFree', ''))
                row.update({key: read(path) for key, path in sensors.items()})
                current_processes = processes()
                elapsed = sample_started - previous_time
                tops = []
                for pid, (name, ticks, birth) in current_processes.items():
                    before = previous_processes.get(pid)
                    if before and before[2] == birth and elapsed > 0:
                        busy = 100 * max(0, ticks - before[1]) / hz / elapsed
                        if busy:
                            tops.append({'pid': pid, 'name': name, 'cpu_percent_one_core': round(busy, 2)})
                process_file.write(json.dumps({'elapsed_seconds': row['elapsed_seconds'],
                                               'top_cpu': sorted(tops, key=lambda p: p['cpu_percent_one_core'], reverse=True)[:10]}) + '\n')
                process_file.flush()
                row['logger_sample_ms'] = round((time.monotonic() - sample_started) * 1000, 3)
                writer.writerow(row)
                system_file.flush()
                previous_cpu, previous_processes, previous_time = (total, idle), current_processes, sample_started
                samples += 1
                next_sample = started + samples * args.interval
                time.sleep(max(0, min(next_sample, started + args.duration + 0.01) - time.monotonic()))
    finally:
        (folder / 'kernel-after.txt').write_text(run(['dmesg']))
        (folder / 'complete.json').write_text(json.dumps({'samples': samples,
            'elapsed_seconds': round(time.monotonic() - started, 3), 'complete': True}))


if __name__ == '__main__':
    main()
