# Peel · ButterflyOS Edition

This is the RG DS Plus in-game menu for Peel 3DS v0.2.3. The source for the
frontend comes from the [upstream release](https://github.com/ievy3/Peel-3DS/releases/tag/v0.2.3).
Keep the upstream license notices and make the corresponding source, local
patches, header, emblem and build scripts available with distributed builds.

Keep the following two upstream downloads together for the image builder.

- `Peel-3DS-v0.2.3-BananaOS-aarch64.zip` supplies the matched core, Mesa, options and notices.
- `Peel-3DS-v0.2.3-source.tar.gz` supplies the frontend, including the upstream play-card patch.

The preview builders check the archive hashes. The host needs Python 3 with
Pillow, GNU patch, tar, unzip and the initialized ROCKNIX AArch64 toolchain.
To build only the frontend from the repository root, run

```sh
python3 tools/build_peel_frontend.py /path/to/Peel-3DS-v0.2.3-source.tar.gz \
  source/rocknix/build.ROCKNIX-RK3566.aarch64/toolchain /tmp/peel
```

The image builder `tools/build_rgds_3ds_preview.py` takes the ZIP path and
finds the source beside it. The Easy preview builder uses the same path
when passed `--peel`. Check the image contains the Liberation Sans regular
and bold fonts in `/usr/share/fonts/liberation`. If the font or panel
initialization fails, Peel falls back to the bitmap menu.

On the handheld, tap M and check both screens. Test the tab touch targets,
L1/R1 tab changes, SELECT scene preview, slot selection and B to return.
Check M + R1 and M + L1 using a disposable state. Peel keeps states in
`/storage/.config/butterflyos/3ds-standalone/states`. The launcher's Azahar
in-game save path is unchanged. Confirm M + START returns to the launcher.
