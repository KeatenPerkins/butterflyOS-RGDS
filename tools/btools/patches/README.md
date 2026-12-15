# PokéDaisy RG DS Plus maintainer handoff

Start with the [committed patch](pokedaisy-v1.6.1-rgds-dual-screen.patch). It is
the source of truth for the changes to PokéDaisy itself. The RG DS repository
owns the patch, launcher, art, and packaging. The public ButterflyOS Tools
release contains the installable ZIP, the signed catalog, and a corresponding
source archive. This tool can be updated independently of the OS image.

## Known baseline

| Item | Qualified version or pin |
| --- | --- |
| ButterflyOS integration commit | `974bdfb` |
| Installed app ID and package version | `pokedaisy`, `1.6.101` |
| PokéDaisy upstream | `v1.6.1`, `386d577967d27dbbd0aedc8760d091af66bebdeb` |
| mGBA | `26b7884bc25a5933960f3cdcd98bac1ae14d42e2` |
| armGBA | `d528d09e750cb781c476a3a21d567fb227679578` |
| zlib | `51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf` |
| Upstream DSperate libretro | `801a2dc2bd9ddc6ec66eefd7b8f621d1d4b8adb6` |
| Public release baseline | `btools-pokedaisy-1.6.101`, catalog sequence 6 |

The [public release](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/tag/btools-pokedaisy-1.6.101)
is a recovery reference if the old checkout or build outputs are gone. The
pinned upstream asset URL and SHA-256 are in
[`prepare_pokedaisy.py`](../prepare_pokedaisy.py). Check the asset's
`SOURCE.txt` and the upstream commit's submodule gitlinks before moving any pins.

## Code map

Use the filenames and symbols below with `rg -n` in the patched upstream
checkout. For the exact code introduced by ButterflyOS, search the named files
in the committed patch.

| Behavior | Where to look |
| --- | --- |
| Two SDL windows and pointer routing | `linux/main.c` — `companion_video`, `pointer_for_window`, `environment`; `linux/rgds_companion_video.h` defines the private RGB565 frame and capability commands shared with the core. |
| Always-visible lower panel, independent dimensions, touch and pause | `libretro/pd_libretro.c` — `split_companion`, `choose_canvas`, `touch_poll`, `draw_companion`, `present_split_companion`, `retro_run`. This common source builds into both mGBA and armGBA cores. |
| Top display aspect, HUD and borders | `libretro/pd_libretro.c` handles the Expand default for a fresh settings file and suppresses the gameplay HUD in split mode. `app/src/main/cpp/pk_wide_gb.c` and `pk_wide.c` implement black margins where the map cannot extend. The two libretro CMake recipes enable those flags. |
| ButterflyOS hotkeys | `linux/main.c` — `rgdsHotkeys`, `rgdsKeys`, `hotkeys_held`, `ffLocked`. |
| Party summary | `3ds/core/pd_ui_party.c` — `pd_ui_summary_page`, `summary_type_color`, `native_summary_icon`, `party_slot`. Smaller text, colored type labels, adjusted dividers, compact dual-type badges, centered sprite bounds, and a red-and-white fallback for unset Poké Ball palettes. |
| Bag and machine details | `3ds/core/pd_ui_bag.c` — `bag_machine`, `description`; `3ds/core/pd_gb_machines.h` holds verified retail Gen 1/2 data from pret's item and move tables. Retail Gen 3 uses the upstream save/move tables. Don’t infer a hack's mapping from a retail item ID. |
| Dex and Map | `3ds/core/pd_ui_dex.c` — `pd_ui_dex_filters` fits four filters in the compact sidebar. `libretro/pd_libretro.c` suppresses orange focus boxes for Dex filters and Bag rows. `3ds/core/pd_ui_map.c` and `pd_ui.h` use `hideMapShortcuts` for **Places** and **Me**. |
| Reusable TMs on RG DS Plus | `libretro/pd_libretro.c` uses the existing `3ds/host/pd_rom_options.c` pattern checks and patches armGBA’s private ROM memory. It invalidates translated instructions when the toggle changes. The mGBA path matches full SHA-1 hashes for English Red, Blue, Yellow, Gold, Silver, and Crystal Rev A, then patches one checked opcode in the core’s private ROM copy. The Gen 1 locations were verified against pret’s pokered and pokeyellow item-use routines. The Gen 2 locations were verified against the pokegold and pokecrystal TM consumption routines. `3ds/core/pd_ui_settings.c` shows **Cheats → Reusable TMs** when the ROM checks pass. |
| Tool launcher, icon and platform gate | [`pokedaisy-launch.sh`](../pokedaisy-launch.sh), [`assets/pokedaisy.png`](../assets/pokedaisy.png), and [`prepare_pokedaisy.py`](../prepare_pokedaisy.py). The launcher sets `POCKET_FULLSCREEN=1` and `POCKET_RGDS_DUAL_SCREEN=1`. Both package and catalog target AArch64 RG DS Plus. The manifest icon serves Tools, while the catalog icon serves Manage Tools. |

The internal top panel is **DSI-2** and the touch panel is **DSI-1** on the
test device. The frontend requests the second SDL display. Verify the physical
output assignment with the compositor during testing. On a single SDL display,
the companion falls back to the upstream presentation. The DS core is carried
from the matching upstream release and is outside the split-companion changes.

Party, Dex, Map, Bag, and Guide should browse by touch during gameplay. Settings
pauses the game. The lower panel redraws on touch and about every two seconds
while idle at normal speed. The upper aspect can change independently of the
lower panel and touch coordinates. Keep the safeguards for actions that affect
the game. The non-DS profile uses **M + R1** fast-forward toggle, **M + L1** load,
**M + R2** save, **M + L2** rewind when enabled, **M + X** menu, and
**M + Start** to exit.

## Rebase and build

1. Start from a clean upstream checkout. Match the release's ARM64 PortMaster
   asset, `SOURCE.txt`, source commit, and submodule pins. Review the upstream
   diff from the baseline for the files above. A clean patch apply checks
   context, so also review ownership of input, canvas, and save paths in the
   newer code. Keep upstream improvements that satisfy the same behavior.
2. Apply the existing patch to a clean checkout of the old pin first if you need
   a reference. Try `git apply --check` against the new pin, then port any
   changed hunks intentionally. Review the resulting diff and save it against
   the new upstream commit. Update the patch filename and this baseline when
   the new build passes.
3. Initialize upstream's pinned mGBA, armGBA and zlib submodules. Use the
   [upstream Linux build notes](https://github.com/lidor30/pokedaisy/blob/386d577967d27dbbd0aedc8760d091af66bebdeb/linux/README.md)
   and a compatible ARM64 toolchain. For the original RG DS test build, the
   compiler and SDL2 came from the ROCKNIX RK3566 sysroot. On that workstation
   the versioned cross GCC executable worked directly, while the compiler
   wrapper and toolchain-host CMake had a host libstdc++ mismatch. Compatible
   host CMake and Ninja, the direct cross compiler, and explicit target SDL2
   include/library paths worked. Configure with `CMAKE_BUILD_TYPE=Release` and
   `CMAKE_TOOLCHAIN_FILE` when cross-compiling.

   | Configure source directory | CMake target | Output for staging |
   | --- | --- | --- |
   | `linux/` | `pokedaisy-linux` | `pokedaisy-linux` |
   | `linux/` | `pokedaisy-ev-editor` | `pokedaisy-ev-editor` |
   | `libretro/` | `pokedaisy_gbc_libretro` | `pokedaisy_gbc_libretro.so` |
   | `libretro/armgba/` | `pokedaisy_gba_libretro` | `pokedaisy_gba_libretro.so` |

   Copy [the EV editor source](../pokedaisy-ev-editor.c) to `linux/ev_editor.c`
   before configuring the Linux targets. **Edit EVs** occupies the first list
   row when the sibling editor executable is installed. The package includes
   the Gen 4 and Gen 5 save helpers, trainer names and a black-backed copy of
   the PokéDaisy icon for the top display. To stage the logo using Pillow:

   ```sh
   python3 - tools/btools/assets/pokedaisy.png ARM64_STAGE/pokedaisy-ev-logo.bmp <<'PYCODE'
   from PIL import Image
   import sys

   icon = Image.open(sys.argv[1]).convert("RGBA")
   background = Image.new("RGBA", icon.size, "black")
   background.alpha_composite(icon)
   background.convert("RGB").save(sys.argv[2])
   PYCODE
   ```

   Use separate build directories. Check the ELF architecture and exported
   libretro entry points before staging. Keep all four outputs from the same
   patched revision. Temporary build paths and test binaries are disposable.
4. Update the upstream tag, commit, and asset checksum in the packager together.
   Stage the rebuilt outputs together and choose a numeric three-part package
   version higher than the installed version. Keep the app ID and the save paths
   stable. The upstream DS binary is pulled from the matching pinned asset.

   ```sh
   python3 tools/btools/prepare_pokedaisy.py \
     --version VERSION --runtime-dir ARM64_STAGE --output PACKAGE_DIR
   ```

   Use `--upstream-archive` with a local copy of the exact pinned ZIP if needed.

## Verify before publishing

- First smoke-test startup with copied saves and a separate data directory.
  Retail Blue, Crystal, LeafGreen, and Emerald are useful reference cases.
  Headless launch checks catch missing dependencies and libretro exports.
  The handheld check covers stylus targets, touch while gameplay runs,
  Settings pause and resume, switching game aspect without lower-panel
  movement, all four move rows, dual-type badges, Dex filters, Map, TM details,
  hotkeys on built-in controls and Bluetooth, save and reload, and clean exit.
- Test the installed launcher through Tools so EmulationStation hands off
  input. A raw SSH launch previously allowed background inputs to open Files.
  The SSH prototype and its copied saves were isolated from the packaged app.
  The normal launcher uses `/storage/.config/pokedaisy`. Preserve this directory
  on update and keep test saves, ROMs, and signing keys out of release assets.
- The `1.6.101` production catalog and installation succeeded on the RG DS.
  The installed shortcut and icon were verified. Gen 3 launched on both
  physical panels using the test runtime. A launch through the production
  Tools shortcut was still pending at handoff.
- Follow [the tool packaging and release guide](../../../docs/POKEMON_APP_PACKAGING.md).
  Authenticate the current catalog and carry forward its other apps with
  [`catalog.py --previous`](../catalog.py). Increment the current production
  sequence, which may now be higher than the baseline above. Check the installer
  accepts RG DS Plus and rejects Miyoo Flip for PokéDaisy, while retaining the
  other tools for both platforms.
- Upload the ZIP, icon, corresponding source, signed catalog and checksums to a
  draft in `KeatenPerkins/ButterflyOS-Tools`. Compare all uploaded asset sizes
  and SHA-256 digests before publishing. Verify the unauthenticated latest
  catalog and perform a real refresh and install. Only publish when authorized.

### Next PokéDaisy version

In the EV editor, map controller **B** to the existing Back action. It should dismiss a confirmation or step back one screen, then close the EV editor and return to PokéDaisy when pressed from the editor’s main screen. Back should never apply pending EV edits.
