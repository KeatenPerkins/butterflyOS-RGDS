# ButterflyOS 3DS prototype for RG DS Plus

The prototype builds Peel 3DS v0.2.0's r29 Azahar RF core with the ButterflyOS
AArch64 toolchain. ButterflyOS 3DS is the working name. Credit for the core
tuning and RG DS Plus work belongs to Noctil Patchworks and the Peel 3DS,
Azahar RF, Azahar, and Citra contributors.

The prototype runs as an optional libretro core and uses the existing
ButterflyOS Nintendo 3DS system tile. Games open in RetroArch using the
system's graphics libraries. The test launcher uses the stacked core layout
across both RG DS Plus panels and gives the core separate save folders.

In the 3DS game list, open a game's options and select RetroArch with the
`butterflyos_3ds` core. Standalone Azahar remains the default. The Peel
library, original artwork, bundled game files, and separate Mesa runtime are
outside this prototype.

## Source and build

Download the v0.2.0 source archive on the [Peel 3DS release page](https://github.com/ievy3/Peel-3DS/releases/tag/v0.2.0).
The build script verifies its SHA-256, applies the published r29 patch stack,
and passes the upstream setting to disable the built-in key blob.

Run the script inside the RG DS builder container with the workspace and
toolchain mounted at their usual paths:

```sh
python3 tools/build_peel_core.py \
  /path/to/Peel-3DS-v0.2.0-source.tar.gz \
  /path/to/new-build-directory \
  "$PWD/source/rocknix/build.ROCKNIX-RK3566.aarch64/toolchain"
```

The test core is `runtime/azahar_libretro.so` in the output directory.
With the extracted prototype package, run the opt-in image builder:

```sh
python3 tools/build_rgds_3ds_preview.py /path/to/ButterflyOS-3DS-0.2.0-prototype
```

Test with homebrew or your own dumped content. Verify game startup, both
displays, touch, audio, save persistence, and quitting with M + Start.

Keep the verified upstream source archive and build script with any
distributed core binary. Retain the upstream license notices with the package.
The [Peel credits and source guide](https://github.com/ievy3/Peel-3DS/blob/main/THIRD_PARTY.md)
describes the separate component terms.
