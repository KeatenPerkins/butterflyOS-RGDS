# Initial DS test set

Use the same user-supplied ROM revision, save and emulator settings when comparing operating systems. ROMs and personal saves are not stored in this repository. Exact file identities and transfer checksums are recorded locally in `bosRGDS/benchmarks/game-transfer-20261114.json`.

| Game | Test purpose | Repeatable scene |
|---|---|---|
| Pokemon Platinum | First Pokemon workload; transitions and dual-screen interface | Walk the same short outdoor route, enter/leave a building and repeat a normal battle |
| Pokemon Black 2 | Second Pokemon workload with different rendering behavior | Repeat the same outdoor section and battle after the introduction |
| Mario Kart DS | 3D motion, frame pacing and controls | Same course in Time Trials, same racer/kart; avoid comparing different courses |
| New Super Mario Bros. | Scrolling/action and audio | Same early level, same route and actions |
| Picross DS | Lower-screen touch and stylus usability | Same practice puzzle; check grid corners and edges without changing calibration |

Start with five measured minutes per performance session after reaching gameplay; do not benchmark a new-game introduction against normal gameplay on another OS. A short Picross functional check is sufficient for touch initially.

Record the emulator name/version, resolution/scaling, frameskip, audio options and visible FPS behavior. Do not equate gameplay FPS with emulation speed. Match brightness, volume, network/Bluetooth state and charging connection. Screen lock is disabled for the stock baseline.

Five titles is a manageable starting set; these are representative workloads, not a claim of exhaustive compatibility or a known worst-case DS stress test.
