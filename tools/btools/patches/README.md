# PokéDaisy dual-screen prototype for RG DS Plus

This patch targets PokéDaisy v1.6.1 at
`386d577967d27dbbd0aedc8760d091af66bebdeb` and its pinned mGBA revision
`26b7884bc25a5933960f3cdcd98bac1ae14d42e2`.

Apply the patch with `git apply` from the root of the upstream checkout.
Initialize the pinned mGBA, armGBA, and zlib submodules and follow the
upstream Linux build instructions. Rebuild `pokedaisy-linux` in `linux/`,
`pokedaisy_gbc_libretro` in `libretro/`, and `pokedaisy_gba_libretro` in
`libretro/armgba/`. Stage them in a separate copy of the matching ARM64
bundle. The upstream armGBA revision is
`d528d09e750cb781c476a3a21d567fb227679578`; zlib is
`51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf`.

Launch with `POCKET_RGDS_DUAL_SCREEN=1` and `POCKET_FULLSCREEN=1`. With two
SDL displays, the frontend requests a second fullscreen window. GB, GBC, and GBA
companions stay visible in that window while the game runs on the
main window. Party, Dex, Map, Bag, and Guide use touch without pausing
the game. Settings pauses gameplay while open. The lower panel redraws
about every two seconds at normal speed and immediately during touch input.
Expand is the default for new split-display settings. The lower layout
keeps its Original dimensions independently of the game aspect.
The top screen hides the gameplay HUD in split-display mode.

The prototype's non-DS profile uses M + R1 to save a state, M + L1 to load
it, M + R2 to toggle fast-forward, M + L2 to rewind when enabled, M + X
to open the PokéDaisy menu, and M + Start twice to quit.

Before adding this to Manage Tools, verify physical display placement,
stylus mapping, controller focus, return from the companion, save and reload,
and return to EmulationStation. DS companion rendering still uses the upstream presentation path. The prototype is separate from the published tool.
