# Licenses and credits

ButterflyOS for RG DS and RG DS+ combines original work and third-party components.
Each component retains its own license and copyright notices.

| Project | Contribution and license information |
| --- | --- |
| ROCKNIX and its JELOS and LibreELEC lineage | Linux distribution, build system, hardware support, and packages. See the [ROCKNIX license notice at our base revision](https://github.com/ROCKNIX/distribution/blob/4fc79d7c6fec6629f1d49a844aaba63f57a7c797/LICENSE.md). |
| U-Boot and Rockchip | The SD image uses U-Boot and Rockchip DDR and trusted firmware binaries. See the [U-Boot source](https://github.com/u-boot/u-boot/tree/v2026.01) and the [Rockchip firmware license at the pinned revision](https://github.com/rockchip-linux/rkbin/blob/3e288fe814e059dd06833495f845cab04ac20a5c/LICENSE). |
| EmulationStation and RetroArch | Game library frontend and libretro frontend. The build recipes pin the source and carry the ButterflyOS patches. See [EmulationStation](https://github.com/ROCKNIX/emulationstation-next) and [RetroArch](https://github.com/libretro/RetroArch). |
| JorreFog, BananaOS, and the melonDS contributors | [BananaDS](https://github.com/JorreFog/SuperDrastic/tree/5ecd2f7be5014dfbd7e134b6feed11d956c3adfc/bananads) is the standalone DS emulator in the preview candidate, based on [melonDS](https://github.com/melonDS-emu/melonDS/tree/906e9ebb27da8c6a715cd7abab4abfe8a8d29427). Both are GPL-3.0-or-later. The build includes their license texts and JorreFog’s third-party notices. Our build recipe and dual-screen patch are in the [BananaDS overlay](../overlay/projects/ROCKNIX/packages/emulators/standalone/bananads-sa). Bslap’s separate DS backend carries its own notices and source references. See [BananaOS](https://github.com/JorreFog/BananaLinux) and [Btools packaging](POKEMON_APP_PACKAGING.md). |
| nibOS and abradburne | The RG DS Plus built-in speakers use the [nibOS AW88166 tuning generator](https://github.com/abradburne/nibos/blob/2cb8642d9e066330275fe9c3c778fd3180b267eb/boards/rg-ds-plus/hw/aw88166-tuning.py). The image includes the [unmodified source, attribution, and GPLv3 license](../overlay/projects/ROCKNIX/packages/linux-firmware/extra-firmware/nibos). The generated low-gain profile bypasses the DSP and replaces the vendor speaker blob. |
| lidor30 and PokéDaisy contributors | The optional Pokémon companion tool. The [ButterflyOS Tools releases](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases) carry the PokéDaisy notices and corresponding source archives for our builds, including the RG DS changes and upstream source pins. See [PokéDaisy](https://github.com/lidor30/pokedaisy). |
| PortMaster and port maintainers | Port installation and game compatibility. Individual ports and any required game files have their own terms. See [PortMaster](https://portmaster.games/). |
| Azahar, bmdhacks, Mesa contributors, and ginkage | [Azahar](https://github.com/Azahar-Emu/Azahar) offers an experimental Vulkan backend using [MaliSX2 v0.6.2](https://github.com/bmdhacks/malisx2/tree/v0.6.2) and the [Vulkan WSI layer](https://github.com/ginkage/vulkan-wsi-layer/tree/40cfec09d0e2d42c5e1f2642cf4cba11e7008112). The release notices include the MaliSX2 manifest and license texts. |
| whovian64, fearkov, and Pocket Native contributors | The [Pocket Native kit](https://github.com/whovian64/pocket-native) is a separate download. Its PC-generated ports use their own runtime. |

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
Stable releases include a separate license notices archive. The original RG DS uses the [model-specific build steps](RG_DS_ORIGINAL.md) on the pinned Plus base. Its signed [tool catalog](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/tag/rgds-family-preview-1) uses [shared package adaptations](../tools/rgds-original/lab-tools.py), including the [Bwitch text patch](../tools/rgds-original/bwitch-native.patch).
Game ROMs, personal saves, and separately obtained game assets are not part
of the distribution.

## Optional apps and emulator packages

- **BananaDS** uses [BananaLinux/SuperDrastic](https://github.com/BananaLinux/SuperDrastic) and melonDS. See the [SDL package build notes](../tools/bananads-update/README.md).
- **Butterfly3DS** combines the [Peel frontend](https://github.com/ievy3/Peel), Azahar, Citra and Mesa contributions with ButterflyOS menu and launcher changes. See the [build notes](../tools/peel/README.md) and the [emulator packages and corresponding sources](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/tag/btools-emulators-33).
- [Btube](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/tag/btools-btube-1.0.1) is an independent optional browser integration. It uses [Brave](https://github.com/brave/brave-core/tree/v1.101.68) (MPL 2.0), [libva](https://github.com/intel/libva) and a modified [libva-v4l2](https://github.com/mxsrc/libva-v4l2) driver. The release includes corresponding integration and driver sources, Debian sources and third-party notices.
- [Bdraw](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/tag/btools-bdraw-0.2.0) and [Bwitch](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/tag/btools-bwitch-0.1.0) are optional apps for both models. Bwitch uses [Streamlink](https://github.com/streamlink/streamlink) for streaming. See the package notices for third-party licenses.
