# First RG DS Plus image

This is a local hardware baseline, not a feature-complete ButterflyOS release.
It uses ROCKNIX's existing interface and packages. Blink, Bdex, Bslap and the
ButterflyOS theme have not been ported into it yet.

## Reproduce

Initialize `source/rocknix` with `git submodule update --init`, then apply all
files in `patches/` in numbered order using `git -C source/rocknix apply`
with the patch path relative to the source checkout (`../../patches/...`).
Run `python3 tools/build_rgds.py` on the development PC with Podman available.
The script requires the pinned local ROCKNIX builder image recorded in it.
Logs and status are written outside Git under `../builds/`.

The source is pinned to `4fc79d7c6fec6629f1d49a844aaba63f57a7c797`.
The patch selects the Plus DTB as the default using the existing Specific image
group, and limits this build family's image configuration to the Plus.
No mkimage or internal-storage installer changes are included.

The only hardware parameter change is the 1.5A charge-current correction described
and tested by the author of https://github.com/ROCKNIX/distribution/pull/3539.
That correction still needs qualification on our own unit.

The first build uses the standard upstream aarch64 package selection, with
32-bit compatibility disabled. It is a new toolchain/package build and can take
many hours. It does not reuse or modify the Flip's build cache.

The unattended build allows 16 compiler workers, with a container limit of
14 GiB RAM and 22 GiB combined RAM/swap to protect the host from exhaustion.
Completed package work is reused when restarting the build.

Syncthing's recipe passes `-buildvcs=false` directly to Go: its release archive
must not acquire metadata from the enclosing ButterflyOS repository. The upstream
Go setup replaces environment GOFLAGS, so setting that flag only in the runner
does not work. The source revision and patch checksums remain in build status.

Avahi's pre-configure hook invokes `autogen.sh` through `PKG_BUILD`, since the
configure toolchain runs that hook from a separate architecture build directory.

## Before flashing

Confirm successful build status, image checksum, archive integrity, partition
layout and the extlinux DTB selection. Use a development SD card. No flashing
is performed by the build script.

## Hardware checks

1. Boot to the menu; enable networking and SSH.
2. Check controls, both display connectors, brightness and lower-screen touch.
3. Test speakers, headphones and volume.
4. Verify charging status and the configured current limit.
5. Launch one DS game and verify the two-screen layout and touch routing.
6. Check clean shutdown and short lid sleep before testing longer sleep.

Keep initial hardware results distinct from later ButterflyOS UI/tool testing.
