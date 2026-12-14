# Repeatable stock / ROCKNIX / ButterflyOS measurements

`tools/benchmark_logger.py` samples exposed Linux interfaces without changing governors, clocks, charging settings or firmware. Run it in `/tmp` on the test device and export results to the local `bosRGDS/benchmarks/` folder before restarting. Temporary results do not survive a reboot.

Example on the device:

```sh
python3 /tmp/bos-benchmark.py --label stock-ds-native --duration 300 --interval 5 --notes 'Record game, emulator, scene, brightness, audio, wireless and cable state'
```

Each invocation creates a unique timestamp/label/PID directory. Files:

- `metadata.json`: environment, discovered sensors and display/input information.
- `system.csv`: CPU utilization, available memory, clocks, temperatures, brightness and raw battery readings.
- `processes.jsonl`: the ten busiest processes per sample; CPU percentage uses one full core as 100 percent.
- `kernel-before.txt` and `kernel-after.txt`: diagnostics bracketing the run.
- `complete.json`: completion marker and sample count.

The initial CPU delta is not a useful average: omit the first sample in comparisons. System CPU utilization covers all cores. RAM fields use KiB. Clock-frequency units follow their sysfs interface: CPU cpufreq normally kHz, devfreq normally Hz. Thermal values are millidegrees Celsius. Missing values remain empty. `logger_sample_ms` measures sampling wall time; it is not equivalent to CPU overhead.

## Stock RG DS Plus findings

Both DRM DSI connectors expose 1024×768 modes. Stock currently uses the performance CPU governor. There are two battery interfaces (`battery` and `cw2015-battery`) with differing percentage and current reports. Preserve both raw series; do not label derived values as measured watts, watt-hours or proven runtime until driver semantics and validity are established. A raw current attribute can be a model-derived estimate rather than a shunt measurement.

## Human observations required

The logger does not measure emulator FPS, emulation speed, audio underruns, touch accuracy or visible rendering defects. Record the emulator's FPS separately where available and report sound, control and visual behavior. Match the game revision, save, scene, emulator settings, resolution, brightness, volume, wireless and power source between runs. Distinguish 30-FPS gameplay at full speed from a slowed 60-FPS title.

First sessions: 120 seconds at an untouched main menu; then 300 seconds of a familiar DS game at native resolution. Do not change settings midway. Keep the original stock card untouched for future comparisons and back it up before flashing any card.

The logger runs for a bounded duration. It does not install a startup service. Capture physical lid/suspend behavior separately; a software suspend alone does not qualify the lid sensor.

## C64 keyboard regression check

The RG DS Plus defaults to VICE x64 in RetroArch, and a user reported full
speed with the existing image. On the next build, compare the same C64 game
and scene with Game controls and Keyboard on the lower panel. Record audio
continuity, VICE speed if available, and CPU use from the benchmark logger.
Check both PAL and NTSC content where possible, since 50 FPS can represent full
speed for PAL. The keyboard view reduces panel queries to game focus only.
Keep the core and timing defaults unless a repeatable slowdown shows a reason
to change them.
