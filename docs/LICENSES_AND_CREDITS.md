# Licenses and credits

ButterflyOS RG DS Plus combines original work and third-party components.
Each component retains its own license and copyright notices.

| Project | Contribution and license information |
| --- | --- |
| ROCKNIX and its JELOS and LibreELEC lineage | Linux distribution, build system, hardware support, and packages. See the [ROCKNIX license notice at our base revision](https://github.com/ROCKNIX/distribution/blob/4fc79d7c6fec6629f1d49a844aaba63f57a7c797/LICENSE.md). |
| U-Boot and Rockchip | The SD image uses U-Boot and Rockchip DDR and trusted firmware binaries. See the [U-Boot source](https://github.com/u-boot/u-boot/tree/v2026.01) and the [Rockchip firmware license at the pinned revision](https://github.com/rockchip-linux/rkbin/blob/3e288fe814e059dd06833495f845cab04ac20a5c/LICENSE). |
| EmulationStation and RetroArch | Game library frontend and libretro frontend. The build recipes pin the source and carry the ButterflyOS patches. See [EmulationStation](https://github.com/ROCKNIX/emulationstation-next) and [RetroArch](https://github.com/libretro/RetroArch). |
| JorreFog and the BananaOS project | Dual-screen reference work, [SuperDrastic](https://github.com/JorreFog/SuperDrastic), and [BananaDS](https://github.com/JorreFog/SuperDrastic/tree/main/bananads) for supported Bslap sessions on the RG DS Plus. The image includes SuperDrastic's MIT license and third-party notices. The Bslap package carries the BananaDS and melonDS notices and source references when that backend is included. See [BananaOS](https://github.com/JorreFog/BananaLinux) and [Btools packaging](POKEMON_APP_PACKAGING.md). |
| Exophase and the DraStic contributors | The image includes the proprietary DraStic binary separately from the SuperDrastic frontend. The image retains the redistribution notice and its supporting forum archive under `/usr/config/drastic/`. Gilead Kutnick’s custom ARM7 and ARM9 BIOS replacements carry their own permissive notice under `/usr/config/drastic/system/`. |
| lidor30 and PokéDaisy contributors | The optional Pokémon companion tool. The [ButterflyOS Tools releases](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases) carry the PokéDaisy notices and corresponding source archives for our builds, including the RG DS changes and upstream source pins. See [PokéDaisy](https://github.com/lidor30/pokedaisy). |
| PortMaster and port maintainers | Port installation and game compatibility. Individual ports and any required game files have their own terms. See [PortMaster](https://portmaster.games/). |

## ButterflyOS software and artwork

See the [ButterflyOS license notice](../overlay/projects/ROCKNIX/packages/misc/butterflyos-pokemon/licenses/BUTTERFLYOS_LICENSE.md)
for original ButterflyOS material and the [theme origin](THEME_ORIGIN.md) for
the design and source history. Per-file license notices apply to the files
they cover. The [Pokémon tools notices](../overlay/projects/ROCKNIX/packages/misc/butterflyos-pokemon/licenses/THIRD_PARTY_NOTICES.md)
credit the data, sprites, libraries, and other work used by Blink, Bdex, and Bslap.

## Release source and notices

The [build guide](FIRST_BUILD.md) records the ROCKNIX base revision and how the
numbered patches and overlay are used to build the image. The repository's
`source/rocknix` submodule pins the upstream source. The patch stack, overlay,
and build recipes describe the ButterflyOS changes and package source pins.
Preview downloads include a separate license notices archive from that build.
Game ROMs, personal saves, and separately obtained game assets are not part
of the preview.
