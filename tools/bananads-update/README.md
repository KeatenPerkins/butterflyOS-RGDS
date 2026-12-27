# BananaDS optional updates for RG DS+

The base image keeps the existing BananaDS 5ecd2f7 build. The optional SDL
package uses b735f96 from Bananalinux/SuperDrastic. Both sources report the
same upstream VERSION. The Tools version starts at 1.0.0 and tracks our
package releases. Keep the separate Bslap backend pinned independently.

From the RG DS+ repository root, with the normal ROCKNIX toolchain initialized,
run these steps sequentially outside any OS build.

```sh
bash tools/bananads-update/build.sh
python3 tools/btools/prepare_bananads.py --output /tmp/rgds-emulator-feed
python3 tests/emulator-runtime-test.py /tmp/rgds-emulator-feed/bananads-*.metadata.json
```

The package build shares the SDL patches with the OS, skips the microphone
backport already included upstream, and uses refreshed touch patch context.
Update the pinned package source, checksum, revision and Tools version
together. Check the license notices and supply corresponding source with
each publication. See [Peel packaging](../peel/README.md) for the other runtime.

Manage Tools shows each emulator as built in before a compatible download
is available. After installing an update, launch a game through Games, verify
the menu, touch, sound, save and exit, then choose **Use built-in** and
relaunch. Use an in-game save across emulator versions. Also test one zipped
DS game. Neither update creates a Tools shortcut or changes emulator overrides.
