# RG DS Plus systems and emulator cores

This inventory covers Stable build `20261209T152932Z`. The core list comes from the image's `/usr/lib/libretro` directory. The system options come from its EmulationStation configuration.

**Current DS and 3DS defaults** — BananaDS and Butterfly3DS (Peel). The inventory below records an earlier build. See [Manage Tools](MANAGE_TOOLS.md#emulator-updates) for current optional updates.

## On-device smoke test

**127 of 127 included RetroArch cores passed the library smoke test.** On an RG DS Plus running the same build, a fresh ARM64 process opened each library with immediate symbol resolution, checked for the expected libretro entry points, and read its API version and core metadata. Each process had a 10-second timeout. This check covers loading and basic API calls. Gameplay, graphics, audio, controls, BIOS requirements, and standalone launchers require separate checks.

Earlier device testing covered Game Boy and Game Boy Color with Gambatte, GBA with mGBA, NES with Nestopia, and PlayStation with ARM64 PCSX-ReARMed. Nintendo DS gameplay and touch were tested separately. The earlier SNES headless result was inconclusive.

## Included RetroArch cores

A dash in the systems column means the core library is included and has no exact-name match in the shipped EmulationStation core options.

| Core | Library ID | EmulationStation system IDs | Smoke test |
| --- | --- | --- | --- |
| EightyOne | `81` | `zx81` | Pass |
| DoubleCherryGB | `DoubleCherryGB` | `gb`, `gbc`, `gbch`, `gbh` | Pass |
| a5200 | `a5200` | `atari5200` | Pass |
| arduous | `arduous` | `arduboy` | Pass |
| armGBA | `armgba` | `gb`, `gba`, `gbc` | Pass |
| arqGBA | `arq_gba` | `gba` | Pass |
| arqN64 | `arq_n64` | `n64` | Pass |
| arqNES | `arq_nes` | `nes` | Pass |
| arqSNES | `arq_snes` | `snes` | Pass |
| Atari800 | `atari800` | `atari5200`, `atari800` | Pass |
| b2 | `b2` | `bbcmicro` | Pass |
| Beetle GBA | `beetle_gba` | `gba`, `gbah`, `gbav` | Pass |
| Beetle Lynx | `beetle_lynx` | `atarilynx` | Pass |
| Beetle NeoPop | `beetle_ngp` | `ngp`, `ngpc` | Pass |
| Beetle PCE Fast | `beetle_pce_fast` | `pcengine`, `pcenginecd`, `tg16`, `tg16cd` | Pass |
| Beetle PCE | `beetle_pce` | `pcengine`, `pcenginecd`, `supergrafx`, `tg16`, `tg16cd` | Pass |
| Beetle PC-FX | `beetle_pcfx` | `pcfx` | Pass |
| Beetle Supafaust | `beetle_supafaust` | `sfc`, `snes`, `snesh`, `snesmsu1` | Pass |
| Beetle SuperGrafx | `beetle_supergrafx` | `pcengine`, `pcenginecd`, `supergrafx`, `tg16`, `tg16cd` | Pass |
| Beetle VB | `beetle_vb` | `virtualboy` | Pass |
| Beetle WonderSwan | `beetle_wswan` | `wonderswan`, `wonderswancolor` | Pass |
| bk | `bk` | `bk` | Pass |
| blueMSX | `bluemsx` | `colecovision`, `msx`, `msx2` | Pass |
| bsnes2014 | `bsnes2014_balanced` | `sfc`, `snes`, `snesh` | Pass |
| bsnes-mercury | `bsnes_mercury_balanced` | `sfc`, `snes`, `snesh` | Pass |
| cap32 | `cap32` | `amstradcpc` | Pass |
| crocods | `crocods` | `amstradcpc` | Pass |
| Daphne | `daphne` | `daphne` | Pass |
| dolphin-emu | `dolphin` | `gamecube`, `wii`, `wiiware` | Pass |
| DOSBox-core | `dosbox_core` | `pc` | Pass |
| DOSBox-pure | `dosbox_pure` | `pc` | Pass |
| EasyRPG Player | `easyrpg` | `easyrpg` | Pass |
| ecwolf | `ecwolf` | — | Pass |
| Libretro-EmuSCV | `emuscv` | `scv` | Pass |
| fake-08 | `fake08` | `pico-8` | Pass |
| FB Alpha 2012 | `fbalpha2012` | `arcade`, `cps1`, `cps2`, `cps3`, `fbn`, `mame`, `neogeo` | Pass |
| FB Alpha | `fbalpha2019` | `arcade`, `fbn`, `mame`, `neogeo` | Pass |
| FinalBurn Neo | `fbneo` | `arcade`, `cps1`, `cps2`, `cps3`, `fbn`, `mame`, `neocd`, `neogeo` | Pass |
| FCEUmm | `fceumm` | `famicom`, `fds`, `nes`, `nesh` | Pass |
| Flycast | `flycast2021` | `atomiswave`, `dreamcast`, `naomi` | Pass |
| Flycast | `flycast` | `atomiswave`, `dreamcast`, `naomi` | Pass |
| fMSX | `fmsx` | `msx`, `msx2` | Pass |
| freeintv | `freeintv` | `intellivision` | Pass |
| FreeJ2ME-Plus | `freej2me` | `j2me` | Pass |
| Fuse | `fuse` | `zxspectrum` | Pass |
| Gambatte | `gambatte` | `gb`, `gbc`, `gbch`, `gbh` | Pass |
| Gearboy | `gearboy` | `gb`, `gbc`, `gbch`, `gbh` | Pass |
| Gearcoleco | `gearcoleco` | `colecovision` | Pass |
| Geargrafx | `geargrafx` | `pcengine`, `pcenginecd`, `supergrafx`, `tg16`, `tg16cd` | Pass |
| Gearlynx | `gearlynx` | `atarilynx` | Pass |
| Gearsystem | `gearsystem` | `gamegear`, `ggh`, `mastersystem`, `sg-1000` | Pass |
| Genesis Plus GX | `genesis_plus_gx` | `gamegear`, `genesis`, `genh`, `ggh`, `mastersystem`, `megacd`, `megadrive-japan`, `megadrive`, `megadriveh`, `segacd`, `sg-1000` | Pass |
| Genesis Plus GX Wide | `genesis_plus_gx_wide` | `genesis`, `genh`, `megadrive-japan`, `megadrive`, `megadriveh` | Pass |
| Geolith | `geolith` | `neocd`, `neogeo` | Pass |
| Game & Watch | `gw` | `gameandwatch` | Pass |
| hakuX | `hakux` | `xbox` | Pass |
| Handy | `handy` | `atarilynx` | Pass |
| Hatari | `hatari` | `atarist` | Pass |
| JAXE | `jaxe` | `chip-8` | Pass |
| LudicrousN64 2K24 Xtreme Amped | `km_ludicrousn64_2k24_xtreme_amped` | `n64` | Pass |
| MAME 2003-Plus | `mame2003_plus` | `arcade`, `cps1`, `cps2`, `cps3`, `fbn`, `mame`, `neogeo` | Pass |
| MAME 2010 | `mame2010` | `arcade`, `cps1`, `cps2`, `cps3`, `fbn`, `mame`, `neogeo` | Pass |
| MAME 2015 | `mame2015` | `arcade`, `fbn`, `mame`, `neogeo` | Pass |
| MAME | `mame` | `arcade`, `fbn`, `gameandwatch`, `gp32`, `mame`, `neogeo` | Pass |
| melonDS | `melonds` | `nds` | Pass |
| melonDS DS | `melondsds` | `nds`, `ndsiware` | Pass |
| Mesen-S | `mesen-s` | `gb`, `gbc`, `gbch`, `gbh`, `satellaview`, `sfc`, `snes`, `snesh` | Pass |
| Mesen | `mesen` | `famicom`, `fds`, `nes`, `nesh` | Pass |
| mGBA | `mgba` | `gb`, `gba`, `gbah`, `gbav`, `gbc`, `gbch`, `gbh` | Pass |
| Mini vMac | `minivmac` | `macintosh` | Pass |
| mojozork | `mojozork` | `zmachine` | Pass |
| Mu | `mu` | `palm` | Pass |
| Mupen64Plus-Next | `mupen64plus_next` | `n64`, `n64dd` | Pass |
| NeoCD | `neocd` | `neocd` | Pass |
| Nestopia | `nestopia` | `famicom`, `fds`, `nes`, `nesh` | Pass |
| Neko Project II kai | `np2kai` | `pc-9800` | Pass |
| O2EM | `o2em` | `odyssey2`, `videopac` | Pass |
| Opera | `opera` | `3do` | Pass |
| ParaLLEl N64 | `parallel_n64` | `n64`, `n64dd` | Pass |
| PCSX-ReARMed | `pcsx_rearmed` | `psx` | Pass |
| PicoDrive | `picodrive` | `gamegear`, `genesis`, `genh`, `ggh`, `mastersystem`, `megacd`, `megadrive-japan`, `megadrive`, `megadriveh`, `sega32x`, `segacd`, `sg-1000` | Pass |
| PokeMini | `pokemini` | `pokemini` | Pass |
| Potator | `potator` | `supervision` | Pass |
| PPSSPP | `ppsspp` | `psp`, `pspminis` | Pass |
| PrBoom | `prboom` | `doom` | Pass |
| ProSystem | `prosystem` | `atari7800` | Pass |
| PUAE | `puae2021` | `amiga`, `amigacd32` | Pass |
| PUAE | `puae` | `amiga`, `amigacd32` | Pass |
| PX68K | `px68k` | `x68000` | Pass |
| QUASI88 | `quasi88` | `pc-8800` | Pass |
| QuickNES | `quicknes` | `famicom`, `fds`, `nes`, `nesh` | Pass |
| RACE | `race` | `ngp`, `ngpc` | Pass |
| SAME_CDI | `same_cdi` | `cdi` | Pass |
| SameBoy | `sameboy` | `gb`, `gbc`, `gbch`, `gbh` | Pass |
| SameDuck | `sameduck` | `megaduck` | Pass |
| SkyEmu | `skyemu` | `gb`, `gba`, `gbah`, `gbav`, `gbc`, `gbch`, `gbh`, `nds` | Pass |
| SMS Plus GX | `smsplus` | `colecovision`, `gamegear`, `ggh`, `mastersystem` | Pass |
| Snes9x 2002 | `snes9x2002` | `satellaview`, `sfc`, `snes`, `snesh` | Pass |
| Snes9x 2005 Plus | `snes9x2005_plus` | `satellaview`, `sfc`, `snes`, `snesh` | Pass |
| Snes9x 2010 | `snes9x2010` | `satellaview`, `sfc`, `snes`, `snesh` | Pass |
| Snes9x | `snes9x` | `satellaview`, `sfc`, `snes`, `snesh`, `snesmsu1`, `sufami` | Pass |
| Stella | `stella` | `atari2600` | Pass |
| SuperSnes9x | `supersnes9x` | `gb`, `gbh`, `satellaview`, `sfc`, `snes`, `snesh`, `snesmsu1`, `sufami` | Pass |
| SwanStation | `swanstation` | `psx` | Pass |
| TGB Dual | `tgbdual` | `gb`, `gbc`, `gbch`, `gbh` | Pass |
| theodore | `theodore` | `moto` | Pass |
| TIC-80 | `tic80` | `tic-80` | Pass |
| TyrQuake | `tyrquake` | — | Pass |
| uae4arm | `uae4arm` | `amiga`, `amigacd32` | Pass |
| Uzem | `uzem` | `uzebox` | Pass |
| VBA Next | `vba_next` | `gba`, `gbah`, `gbav` | Pass |
| VBA-M | `vbam` | `gb`, `gba`, `gbah`, `gbav`, `gbc`, `gbch`, `gbh` | Pass |
| VecX | `vecx` | `vectrex` | Pass |
| VICE x128 | `vice_x128` | `c128` | Pass |
| VICE x64 | `vice_x64` | `c64` | Pass |
| VICE xpet | `vice_xpet` | `pet` | Pass |
| VICE xplus4 | `vice_xplus4` | `c16` | Pass |
| VICE xvic | `vice_xvic` | `vic20` | Pass |
| Vircon32 | `vircon32` | `vircon32` | Pass |
| Virtual Jaguar | `virtualjaguar` | `atarijaguar` | Pass |
| vitaQuakeII | `vitaquake2-rogue` | — | Pass |
| vitaQuakeII | `vitaquake2-xatrix` | — | Pass |
| vitaQuakeII | `vitaquake2-zaero` | — | Pass |
| vitaQuakeII | `vitaquake2` | — | Pass |
| WASM-4 | `wasm4` | `wasm4` | Pass |
| x1 | `x1` | `x1` | Pass |
| YabaSanshiro | `yabasanshiro` | `saturn` | Pass |

## Systems and emulator options

In **Games**, highlight a system and press **X** to see its emulator options. Bold marks the default declared in the shipped configuration. Some entries are launchers for external software. Entries marked **library absent** have no matching file in the image’s RetroArch core directory. This table describes the shipped configuration and hardware performance varies by game.

| System | Game folder | Configured options |
| --- | --- | --- |
| 3DO | `roms/3do` | **`opera`** |
| Nintendo 3DS | `roms/3ds` | **`azahar / azahar-sa` (standalone or external launcher)** |
| Amiga | `roms/amiga` | **`puae2021`**, `puae`, `uae4arm`, `amiberry / amiberry` (standalone or external launcher) |
| Amiga CD32 | `roms/amigacd32` | **`puae2021`**, `puae`, `uae4arm` |
| Amstrad CPC | `roms/amstradcpc` | **`crocods`**, `cap32` |
| Arcade | `roms/arcade` | **`mame2003_plus`**, `mame2010`, `mame2015`, `fbneo`, `fbalpha2012`, `fbalpha2019`, `mame` |
| Arduboy | `roms/arduboy` | **`arduous`** |
| Atari 2600 | `roms/atari2600` | **`stella`** |
| Atari 5200 | `roms/atari5200` | **`a5200`**, `atari800` |
| Atari 7800 | `roms/atari7800` | **`prosystem`** |
| Atari 800 | `roms/atari800` | **`atari800`** |
| Atari Jaguar | `roms/atarijaguar` | **`virtualjaguar`** |
| Atari Lynx | `roms/atarilynx` | **`handy`**, `beetle_lynx`, `gearlynx`, `mednafen / lynx` (standalone or external launcher) |
| Atari ST | `roms/atarist` | **`hatari`**, `hatarisa / hatarisa` (standalone or external launcher) |
| Atomiswave | `roms/atomiswave` | **`flycast2021`**, `flycast`, `flycast / flycast-sa` (standalone or external launcher) |
| BBC Micro | `roms/bbcmicro` | **`b2`** |
| BK | `roms/bk` | **`bk`** |
| Commodore 128 | `roms/c128` | **`vice_x128`**, `vicesa / x128` (standalone or external launcher) |
| Commodore 16 | `roms/c16` | **`vice_xplus4`**, `vicesa / xplus4` (standalone or external launcher) |
| Commodore 64 | `roms/c64` | **`vice_x64`**, `vicesa / x64sc` (standalone or external launcher) |
| CD-i | `roms/cdi` | **`same_cdi`** |
| Fairchild Channel F | `roms/channelf` | **`freechaf` (library absent)** |
| CHIP-8 / S-CHIP / XO-CHIP | `roms/chip-8` | **`jaxe`** |
| ColecoVision | `roms/coleco` | **`gearcoleco`**, `bluemsx`, `smsplus` |
| CPS-I | `roms/cps1` | **`fbneo`**, `mame2003_plus`, `mame2010`, `fbalpha2012`, `AdvanceMame / AdvanceMame` (standalone or external launcher) |
| CPS-II | `roms/cps2` | **`fbneo`**, `mame2003_plus`, `mame2010`, `fbalpha2012`, `AdvanceMame / AdvanceMame` (standalone or external launcher) |
| CPS-III | `roms/cps3` | **`fbneo`**, `mame2003_plus`, `mame2010`, `fbalpha2012`, `AdvanceMame / AdvanceMame` (standalone or external launcher) |
| Daphne | `roms/daphne` | **`hypseus-singe / hypseus-singe` (standalone or external launcher)**, `daphne` |
| Doom | `roms/doom` | **`gzdoom / gzdoom-sa` (standalone or external launcher)**, `prboom` |
| Dreamcast | `roms/dreamcast` | **`flycast2021`**, `flycast`, `flycast / flycast-sa` (standalone or external launcher) |
| EasyRPG | `roms/easyrpg` | **`easyrpg`** |
| Famicom | `roms/famicom` | **`nestopia`**, `fceumm`, `quicknes`, `mesen`, `mednafen / nes` (standalone or external launcher) |
| Final Burn Neo | `roms/fbneo` | **`fbneo`**, `mame2003_plus`, `mame2010`, `mame2015`, `mame`, `fbalpha2012`, `fbalpha2019` |
| Famicom Disk System | `roms/fds` | **`nestopia`**, `fceumm`, `quicknes`, `mesen`, `mednafen / nes` (standalone or external launcher) |
| Game & Watch | `roms/gameandwatch` | **`gw`**, `mame` |
| GameCube | `roms/gamecube` | **`dolphin / dolphin-sa-gc` (standalone or external launcher)**, `dolphin / dolphin-qt-gc` (standalone or external launcher), `dolphin` |
| Game Gear | `roms/gamegear` | **`gearsystem`**, `genesis_plus_gx`, `picodrive`, `smsplus`, `mednafen / gg` (standalone or external launcher) |
| Game Boy | `roms/gb` | **`gambatte`**, `armgba`, `sameboy`, `gearboy`, `tgbdual`, `mgba`, `vbam`, `DoubleCherryGB`, `skyemu`, `mesen-s`, `supersnes9x`, `mednafen / gb` (standalone or external launcher) |
| Game Boy Advance | `roms/gba` | **`mgba`**, `arq_gba`, `armgba`, `vbam`, `vba_next`, `beetle_gba`, `skyemu`, `gpsp` (library absent), `mednafen / gba` (standalone or external launcher) |
| Game Boy Advance (Hacks) | `roms/gbah` | **`mgba`**, `vbam`, `vba_next`, `beetle_gba`, `skyemu`, `gpsp` (library absent), `mednafen / gba` (standalone or external launcher) |
| Game Boy Advance video | `roms/gbav` | **`mgba`**, `vbam`, `vba_next`, `beetle_gba`, `skyemu`, `gpsp` (library absent), `mednafen / gba` (standalone or external launcher) |
| Game Boy Color | `roms/gbc` | **`gambatte`**, `armgba`, `sameboy`, `gearboy`, `tgbdual`, `mgba`, `vbam`, `DoubleCherryGB`, `skyemu`, `mesen-s`, `mednafen / gb` (standalone or external launcher) |
| Game Boy Color (Hacks) | `roms/gbch` | **`gambatte`**, `sameboy`, `gearboy`, `tgbdual`, `mgba`, `vbam`, `DoubleCherryGB`, `skyemu`, `mesen-s`, `mednafen / gb` (standalone or external launcher) |
| Game Boy (Hacks) | `roms/gbh` | **`gambatte`**, `sameboy`, `gearboy`, `tgbdual`, `mgba`, `vbam`, `DoubleCherryGB`, `skyemu`, `mesen-s`, `supersnes9x`, `mednafen / gb` (standalone or external launcher) |
| Genesis | `roms/genesis` | **`genesis_plus_gx`**, `genesis_plus_gx_wide`, `picodrive`, `mednafen / md` (standalone or external launcher) |
| Genesis (Hacks) | `roms/genh` | **`genesis_plus_gx`**, `genesis_plus_gx_wide`, `picodrive`, `mednafen / md` (standalone or external launcher) |
| Game Gear (Hacks) | `roms/gamegearh` | **`gearsystem`**, `genesis_plus_gx`, `picodrive`, `smsplus`, `mednafen / gg` (standalone or external launcher) |
| GP32 | `roms/gp32` | **`mame`** |
| iDtech | `.config/idtech` | **`idtech` (library absent)** |
| Intellivision | `roms/intellivision` | **`freeintv`** |
| iOS | `roms/ios` | **`touchhle / touchhle-sa` (standalone or external launcher)** |
| J2ME | `roms/j2me` | **`freej2me`** |
| Macintosh | `roms/mac` | **`minivmac`** |
| MAME | `roms/mame` | **`mame2003_plus`**, `mame2010`, `mame2015`, `mame`, `fbneo`, `fbalpha2012`, `fbalpha2019` |
| Master System | `roms/mastersystem` | **`gearsystem`**, `genesis_plus_gx`, `picodrive`, `smsplus`, `mednafen / sms` (standalone or external launcher) |
| Mega CD | `roms/megacd` | **`genesis_plus_gx`**, `picodrive` |
| Mega Drive | `roms/megadrive-japan` | **`genesis_plus_gx`**, `genesis_plus_gx_wide`, `picodrive`, `mednafen / md` (standalone or external launcher) |
| Mega Drive | `roms/megadrive` | **`genesis_plus_gx`**, `genesis_plus_gx_wide`, `picodrive`, `mednafen / md` (standalone or external launcher) |
| Mega Drive (Hacks) | `roms/megadriveh` | **`genesis_plus_gx`**, `genesis_plus_gx_wide`, `picodrive`, `mednafen / md` (standalone or external launcher) |
| Mega Duck | `roms/megaduck` | **`sameduck`** |
| MO/TO family (TO7, TO7/70, TO8, TO8D, TO9, TO9+, MO5 and MO6) | `roms/moto` | **`theodore`** |
| MSX | `roms/msx` | **`bluemsx`**, `fmsx` |
| MSX 2 | `roms/msx2` | **`bluemsx`**, `fmsx` |
| Nintendo 64 | `roms/n64` | **`mupen64plus_next`**, `arq_n64`, `km_ludicrousn64_2k24_xtreme_amped`, `parallel_n64`, `mupen64plus / mupen64plus-sa` (standalone or external launcher) |
| Nintendo 64 Disk Drive | `roms/n64dd` | **`mupen64plus_next`**, `parallel_n64`, `mupen64plus / mupen64plus-sa` (standalone or external launcher) |
| Naomi | `roms/naomi` | **`flycast2021`**, `flycast`, `flycast / flycast-sa` (standalone or external launcher) |
| Nintendo DS | `roms/nds` | **`bananads / bananads-sa` (standalone or external launcher)**, `melonds`, `melondsds`, `desmume` (library absent), `skyemu`, `melonds / melonds-sa` (standalone or external launcher), `dsperate / dsperate-sa` (standalone or external launcher) |
| Nintendo DSiWare | `roms/ndsiware` | **`melondsds`**, `melonds / melonds-sa` (standalone or external launcher), `dsperate / dsperate-sa` (standalone or external launcher) |
| Neo Geo CD | `roms/neocd` | **`neocd`**, `fbneo`, `geolith` |
| Neo Geo | `roms/neogeo` | **`fbneo`**, `mame2003_plus`, `fbalpha2012`, `fbalpha2019`, `mame2010`, `mame2015`, `mame`, `geolith` |
| Nintendo Entertainment System | `roms/nes` | **`nestopia`**, `arq_nes`, `fceumm`, `quicknes`, `mesen`, `mednafen / nes` (standalone or external launcher) |
| NES (Hacks) | `roms/nesh` | **`nestopia`**, `fceumm`, `quicknes`, `mesen`, `mednafen / nesh` (standalone or external launcher) |
| Neo Geo Pocket | `roms/ngp` | **`beetle_ngp`**, `race`, `mednafen / ngp` (standalone or external launcher) |
| Neo Geo Pocket Color | `roms/ngpc` | **`beetle_ngp`**, `race`, `mednafen / ngp` (standalone or external launcher) |
| Odyssey 2 | `roms/odyssey` | **`o2em`** |
| OpenBOR | `roms/openbor` | **`OpenBOR / OpenBOR` (standalone or external launcher)** |
| Palm OS | `roms/palm` | **`mu`** |
| PC-8800 | `roms/pc88` | **`quasi88`** |
| PC-9800 | `roms/pc98` | **`np2kai`** |
| DOS | `roms/pc` | **`dosbox_pure`**, `dosbox_core` |
| PC Engine | `roms/pcengine` | **`beetle_pce_fast`**, `beetle_pce`, `beetle_supergrafx`, `geargrafx`, `mednafen / pce` (standalone or external launcher), `mednafen / pce_fast` (standalone or external launcher) |
| PC Engine CD | `roms/pcenginecd` | **`beetle_pce_fast`**, `beetle_pce`, `beetle_supergrafx`, `geargrafx`, `mednafen / pce` (standalone or external launcher), `mednafen / pce_fast` (standalone or external launcher) |
| PC-FX | `roms/pcfx` | **`beetle_pcfx`**, `mednafen / pcfx` (standalone or external launcher) |
| Commodore PET | `roms/pet` | **`vice_xpet`** |
| PICO-8 | `roms/pico-8` | **`pico-8 / pico8` (standalone or external launcher)**, `fake08` |
| Pokémon Mini | `roms/pokemini` | **`pokemini`** |
| Ports | `roms/ports` | **`portmaster / portmaster` (standalone or external launcher)** |
| PlayStation 2 | `roms/ps2` | **`armsx2 / armsx2-sa` (standalone or external launcher)** |
| PlayStation Portable | `roms/psp` | **`ppsspp / ppsspp-sa` (standalone or external launcher)**, `ppsspp` |
| PSP Minis | `roms/pspminis` | **`ppsspp / ppsspp-sa` (standalone or external launcher)**, `ppsspp` |
| PlayStation Vita | `roms/psvita` | **`vita3k / vita3k-sa` (standalone or external launcher)** |
| PlayStation | `roms/psx` | **`pcsx_rearmed`**, `swanstation` |
| Satellaview | `roms/satellaview` | **`snes9x`**, `snes9x2010`, `snes9x2002`, `snes9x2005_plus`, `supersnes9x`, `mesen-s` |
| Saturn | `roms/saturn` | **`yabasanshiro / yabasanshiro-pirry-sa` (standalone or external launcher)**, `yabasanshiro`, `yabadabadoo` (library absent) |
| ScummVM | `.config/scummvm/games` | **`scummvm-sa / scummvm` (standalone or external launcher)** |
| Super Cassette Vision | `roms/scv` | **`emuscv`** |
| Sega 32X | `roms/sega32x` | **`picodrive`** |
| Sega CD | `roms/segacd` | **`genesis_plus_gx`**, `picodrive` |
| Super Famicom | `roms/sfc` | **`snes9x`**, `snes9x2010`, `snes9x2002`, `snes9x2005_plus`, `supersnes9x`, `beetle_supafaust`, `bsnes_mercury_balanced`, `bsnes2014_balanced`, `mesen-s`, `mednafen / snes_faust` (standalone or external launcher) |
| SG-1000 | `roms/sg-1000` | **`gearsystem`**, `genesis_plus_gx`, `picodrive` |
| Super Nintendo | `roms/snes` | **`snes9x`**, `arq_snes`, `snes9x2010`, `snes9x2002`, `snes9x2005_plus`, `supersnes9x`, `beetle_supafaust`, `bsnes_mercury_balanced`, `bsnes2014_balanced`, `mesen-s`, `mednafen / snes_faust` (standalone or external launcher) |
| Super Nintendo (Hacks) | `roms/snesh` | **`snes9x`**, `snes9x2010`, `snes9x2002`, `snes9x2005_plus`, `supersnes9x`, `beetle_supafaust`, `bsnes_mercury_balanced`, `bsnes2014_balanced`, `mesen-s`, `mednafen / snes_faust` (standalone or external launcher) |
| Super NES MSU-1 | `roms/snesmsu1` | **`snes9x`**, `supersnes9x`, `beetle_supafaust`, `mednafen / snes_faust` (standalone or external launcher) |
| SuFami Turbo | `roms/sufami` | **`snes9x`**, `supersnes9x` |
| SuperGrafx | `roms/sgfx` | **`beetle_supergrafx`**, `beetle_pce`, `geargrafx`, `mednafen / pce` (standalone or external launcher), `mednafen / pce_fast` (standalone or external launcher) |
| Supervision | `roms/supervision` | **`potator`** |
| TurboGrafx-16 | `roms/tg16` | **`beetle_pce_fast`**, `beetle_pce`, `beetle_supergrafx`, `geargrafx`, `mednafen / pce` (standalone or external launcher), `mednafen / pce_fast` (standalone or external launcher) |
| TurboGrafx-CD | `roms/tg16cd` | **`beetle_pce_fast`**, `beetle_pce`, `beetle_supergrafx`, `geargrafx`, `mednafen / pce` (standalone or external launcher), `mednafen / pce_fast` (standalone or external launcher) |
| TIC-80 | `roms/tic-80` | **`tic80`** |
| Uzebox | `roms/uzebox` | **`uzem`** |
| Vectrex | `roms/vectrex` | **`vecx`** |
| VIC-20 | `roms/vic20` | **`vice_xvic`**, `vicesa / xvic` (standalone or external launcher) |
| VideoPac | `roms/videopac` | **`o2em`** |
| Vircon32 | `roms/vircon32` | **`vircon32`** |
| Virtual Boy | `roms/virtualboy` | **`beetle_vb`**, `mednafen / vb` (standalone or external launcher) |
| WASM-4 | `roms/wasm4` | **`wasm4`** |
| Wii | `roms/wii` | **`dolphin / dolphin-sa-wii` (standalone or external launcher)**, `dolphin / dolphin-qt-wii` (standalone or external launcher), `dolphin` |
| WiiWare | `roms/wiiware` | **`dolphin / dolphin-sa-wii` (standalone or external launcher)**, `dolphin / dolphin-qt-wii` (standalone or external launcher), `dolphin` |
| Wonderswan | `roms/wonderswan` | **`beetle_wswan`**, `mednafen / wswan` (standalone or external launcher) |
| Wonderswan Color | `roms/wonderswancolor` | **`beetle_wswan`**, `mednafen / wswan` (standalone or external launcher) |
| X1 | `roms/x1` | **`x1`** |
| x68000 | `roms/x68000` | **`px68k`** |
| Xbox | `roms/xbox` | **`hakux`** |
| Z-machine | `roms/zmachine` | **`mojozork`** |
| ZX81 | `roms/zx81` | **`81`** |
| ZX Spectrum | `roms/zxspectrum` | **`fuse`** |
