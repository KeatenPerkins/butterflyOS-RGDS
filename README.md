# ButterflyOS for Anbernic RG DS and RG DS+

| RG DS · two sticks | RG DS+ · one stick |
| :---: | :---: |
| <img src="artwork/device/rgds-original.png" alt="Original RG DS with two sticks" width="190"> | <img src="artwork/device/rgds+.png" alt="RG DS Plus with one stick" width="190"> |

ButterflyOS is a ROCKNIX-based system for Anbernic’s dual-screen handhelds. Browse your library on the upper screen, use touch or buttons on the lower screen, and install optional tools over Wi-Fi.

[Install](#get-started) · [Add games](#add-games-and-ports) · [M-button shortcuts](#m-button-hotkeys) · [Manage Tools](#add-tools) · [Media](#music-video-and-playlists) · [Update](#updates-and-backups)

## Download ButterflyOS

| Your handheld | Fresh install | Verify |
| --- | --- | --- |
| **RG DS** · two sticks · 640 × 480 | [Download RG DS image](https://github.com/KeatenPerkins/butterflyOS-RGDS/releases/download/stable-rgds-20261230T212544Z/ButterflyOS-RGDS-20261230T212544Z.img.gz) | [SHA-256](https://github.com/KeatenPerkins/butterflyOS-RGDS/releases/download/stable-rgds-20261230T212544Z/ButterflyOS-RGDS-20261230T212544Z.img.gz.sha256) |
| **RG DS+ (Plus)** · one stick · 1024 × 768 | [Download RG DS+ image](https://github.com/KeatenPerkins/butterflyOS-RGDS/releases/download/stable-20261227T020153Z/ButterflyOS-RGDS-Plus-20261227T020153Z.img.gz) | [SHA-256](https://github.com/KeatenPerkins/butterflyOS-RGDS/releases/download/stable-20261227T020153Z/ButterflyOS-RGDS-Plus-20261227T020153Z.img.gz.sha256) |

**Flash only the image for your model.** Use the `.img.gz` file for a new card. The `.tar` file is for the built-in updater. Flashing erases the selected card.

Already using ButterflyOS? Choose **System Settings → Update Channel → Stable**, then **Update ButterflyOS**. Each model receives its own updates. [Release notes and older builds](https://github.com/KeatenPerkins/butterflyOS-RGDS/releases)

## What’s new in Stable

This is the **first Stable release for the original RG DS**. It includes a 640 × 480 welcome wizard and home menu, artwork for the dual-stick model, and downloadable tools with compact layouts. EasyCast and EasyPSP are the defaults for Dreamcast and PSP when set to Auto.

The [RG DS+ Stable build](https://github.com/KeatenPerkins/butterflyOS-RGDS/releases/tag/stable-20261227T020153Z) is unchanged. Both models support the following features.

- Update **BananaDS** and **Butterfly3DS** from [Manage Tools](docs/MANAGE_TOOLS.md) without downloading a full OS image. Choose **Use Built-In** to switch back.
- Exiting Butterfly3DS now returns you to the folder and game you selected.
- Try **Bdraw** for drawing with the stylus, **Bwitch** for Twitch streams or **Btube** for YouTube. All three are optional downloads.
- The Tools grid checks installed artwork directly and uses built-in icons if the installed artwork is missing.

## Get started

1. **Back up the microSD card you plan to use.** Flashing erases the selected card.
2. Download your model’s `.img.gz` image and its matching checksum using
   the download section above. Use an OTA update when your update channel offers a newer build.
3. Verify the image against its matching SHA-256 checksum. Write the disk image
   with an image flasher, such as balenaEtcher, and safely eject the card.
4. With the handheld powered off, insert the card into the OS slot and boot.
   Let the first boot finish setting up storage. Follow **Welcome & Setup** to
   set your language, time zone and network preferences.

**Original RG DS owners** can leave Android installed. ButterflyOS boots from microSD. To return to Android, power off and remove the card. If Android asks to format your ButterflyOS card, cancel the prompt.

Use the [Miyoo Flip release](https://github.com/KeatenPerkins/butterflyOS) for a
Flip. Each handheld needs its own image.

## Add games and ports

Copy your own game files into the matching system folders under `roms` on the
STORAGE partition. Examples include `roms/nds` for Nintendo DS, `roms/gba` for
Game Boy Advance and `roms/psx` for PlayStation. Put any firmware files required by
your chosen emulator in `roms/bios`.

### Refresh the game and media lists

1. After copying files, return to the ButterflyOS home screen.
2. Press **Start** and choose **Game Settings → Update Gamelists**.
3. Choose **Yes** and wait for the menu to reload. Open **Games** or **Media**
   to find the files you added.

Open **Tools → Files** to manage files on the handheld or use
[Web File Transfer](docs/WEB_FILE_TRANSFER.md) from a computer on your local
network. In **Games**, press **X** on a system folder to change its emulator or
core. See [Artwork Scraping](docs/SCRAPING.md) to fetch box art and set up a
personal ScreenScraper account. Compatible ports with launch scripts go in `roms/ports` and appear under
**Ports**. Available emulators and performance vary by game.

### Pocket Native on RG DS Plus

1. Build your own Nintendo 3DS game dump on a PC with the
   [Pocket Native kit](https://github.com/whovian64/pocket-native/blob/master/START_HERE.md).
2. Copy the entire generated `Pocket Native` folder into `roms/ports`. Keep
   its original launcher scripts and the `pocket-native` runtime together.
3. Follow the [refresh steps](#refresh-the-game-and-media-lists) and look under
   **Games → Ports**.

If Ports or the game is missing after refreshing, add a launcher directly in
`roms/ports` that calls the generated script. For example, save this as
`roms/ports/Pokémon Alpha Sapphire.sh`, matching the filename inside your
`Pocket Native` folder. On Linux, make the new script executable with
`chmod +x`, then refresh again.

```bash
#!/bin/bash
exec "$(dirname "$0")/Pocket Native/Pokémon Alpha Sapphire.sh" "$@"
```

Tested on the RG DS Plus with the stock **Pocket Native v0.6.6** kit and
**Pokémon Alpha Sapphire (USA)**. Tap **M** to open Pocket Native's pause menu.
Under **Display → Render resolution**, use **1×** for native 3DS resolution
or try a higher setting if the game runs smoothly.

| Hotkey | Action |
| --- | --- |
| **Tap M** | Open the pause menu (confirmed on ButterflyOS). |
| **M + Start** | Quit Pocket Native. |
| **Tap L2** or **M + L1** | Swap the screens. |
| **M + R1** | Switch between the two-screen and single-screen layouts. |
| **M + Select** | Cycle the D-pad between D-pad, Circle Pad, and touch cursor. |

Pocket Native documents these combinations using **FN**, which corresponds to
**M** on the tested unit. The combinations other than opening the pause menu
have yet to be verified on ButterflyOS. The upstream **L3 + R2** menu shortcut
didn't respond on the tested unit.

Pocket Native includes its own runtime and uses the system Mali-G52 OpenGL ES
driver on the RG DS Plus. For original 3DS game dumps in `roms/3ds`, Azahar
offers **Vulkan (MaliSX2 Experimental)** under its graphics backend options.
That driver option applies to Azahar.

### Optional second game card

**RG DS+ only.** On the original RG DS, keep games and media on the OS card.

Use the second microSD slot for a separate game library. Copy games into the
matching system folders under `roms` on that card. After copying, follow the
[refresh steps](#refresh-the-game-and-media-lists). The **Second Game Card** shortcut in Web File Transfer also
appears when the card is mounted.

To prepare a blank or reusable card on the device, choose **Tools → Format 2nd
SD Card**. The tool formats the second card as exFAT and creates game and media
folders. **Formatting erases that card.** Check the target and back up anything
you want to keep before confirming.

### Emulator settings and RetroAchievements

See [Systems, emulator cores, and smoke-test results](docs/SYSTEMS_AND_CORES.md)
for an earlier RG DS+ inventory. The original RG DS has not been smoke-tested against that entire list.

BananaDS is the default for Nintendo DS. It loads `.nds` files and ZIPs
with one DS game. Existing compatible DraStic in-game saves are copied to a
BananaDS `.sav` on first launch if one does not exist. Save states are
emulator-specific.

In **Games**, press **X** on a system folder to open its configuration, then
choose the emulator and core. You can also use **Start → Game Settings → Per
System Advanced Configuration**. To override the default for one game, press
**X** on that game and choose **Advanced Game Options**. Prefer an in-game save
before switching cores because save states may depend on the core that made
them.

For supported games and cores, add your account under **Start → Game Settings
→ RetroAchievements Settings**. To fetch box art and add a personal
ScreenScraper account, see [Artwork Scraping](docs/SCRAPING.md).

## Add tools

Open **Tools** and press **Y** for **Manage Tools**. Select an app, refresh the
catalog if needed, and confirm installation. Installed tools appear in the
regular **Tools** menu. Return to Manage Tools for updates or removal.

| Tool | What it does |
| --- | --- |
| [**Bdraw**](docs/MANAGE_TOOLS.md#bdraw) | Draw below with the stylus, preview above and save PNGs in `media/Drawings`. |
| [**Bwitch**](docs/MANAGE_TOOLS.md#bwitch) | Watch Twitch streams, save channels or link your account to browse followed channels. |
| [**Btube**](docs/MANAGE_TOOLS.md#btube) | Watch YouTube on the upper screen and use the touchpad and keyboard below. Experimental. |
| [**Blink**](docs/BLINK.md) | Copy or swap boxed Pokémon between local saves, trigger eligible trade evolutions, and add supported gifts and events. For example, carry a Pokémon from **Blue → Crystal → Emerald → Platinum** in three steps. |
| [**Bdex**](docs/BDEX.md) | Build a collection from your saves, inspect sprites and stats, see where to find missing Pokémon in supported games, and export compatible Pokémon back to a PC box. For example, combine Red and Blue imports in one Gen 1 collection. |
| [**Bslap**](docs/BSLAP.md) | Trade and battle in-game over your local network. For example, link Ruby with Sapphire or trade between Blue and Crystal through Time Capsule. Gen 4 and 5 links are RG DS+ only. **Gen 5 multiplayer is experimental** and may slow down or encounter communication errors over Wi-Fi. |
| **PokéDaisy** | Show supported Pokémon game information on the lower display. Testing so far covers **Generations 1, 2 and 3**. |

See the [Pokémon tools guide](docs/POKEMON_TOOLS.md) for game and save
requirements. Tool downloads are hosted in [ButterflyOS-Tools](https://github.com/KeatenPerkins/ButterflyOS-Tools).

### Update DS and 3DS emulators

In **Manage Tools**, select **BananaDS** or **Butterfly3DS** and choose **Update**. Keep launching games through **Games**. The emulator updates do not add separate Tools shortcuts. Save in-game before switching versions because save states may be incompatible. [Versions, fallback and troubleshooting](docs/MANAGE_TOOLS.md#emulator-updates)

## M-button hotkeys

**M** is the handheld's Menu button. For combinations, hold **M** while
pressing the other button. Bluetooth controllers use their configured
Menu or Guide button for supported in-game shortcuts.

| Where | Input | Action |
| --- | --- | --- |
| System | **M + Volume Up / Down** | Adjust both screens together in 5% steps. If they differ, the first press matches both to the dimmer screen. Audio volume stays at the current level. |
| RetroArch | **Tap M** | Open or close the emulator menu. |
| RetroArch | **M + R1** | Toggle fast-forward. |
| RetroArch | **M + R2** | Save a state. |
| RetroArch | **M + L1** | Load a state. |
| RetroArch | **M + Start** | Exit the game. Hold M and tap Start once. |
| RetroArch | **M + Y** | Toggle the FPS display. |
| RetroArch | **M + D-pad Left / Right** | Select the previous or next save-state slot. |
| RetroArch | **M + L2** | Rewind when enabled and supported by the core. |
| Butterfly3DS (Peel) | **Tap M** | Open the pause menu. Hold **M** and tap **Start** to exit. |
| BananaDS | **Tap M** | Open or close the pause menu. |
| BananaDS | **M + R1** | Toggle fast-forward. |
| BananaDS | **M + R2** | Save a state to slot 1. |
| BananaDS | **M + L1** | Load the state from slot 1. |
| BananaDS | **M + Start** | Exit the game. Hold M and tap Start once. |
| Saturn (standalone Yaba Sanshiro) | **Tap M** | Open or close the emulator menu. |
| Saturn (standalone Yaba Sanshiro) | **M + R2** | Save a state to slot 0. |
| Saturn (standalone Yaba Sanshiro) | **M + L1** | Load the state from slot 0 when Hardcore mode allows it. |
| Saturn (standalone Yaba Sanshiro) | **M + Start** | Exit the game. Hold M and tap Start once. |
| Bslap Gen 4 and 5 | **M + Start** | Exit the multiplayer game. Save in-game first to keep your progress. |
| Standalone emulators and Tools | **M + Start** | Close the game or tool launched from ButterflyOS. |

The same exit shortcut applies across all RetroArch cores. The RetroArch rows
apply when **Autoconfigure RetroArch Hotkeys** is enabled.
Custom RetroArch bindings can differ. The built-in DualSense profile also lists
**M + X** for the RetroArch menu, **M + A** for pause and **M + B** for a
screenshot when using that profile's own hotkey bindings. Other standalone
emulators can use their own controls.

### Set M on a Bluetooth controller

1. Pair the controller and leave only the controller you want to configure connected.
2. Open **Settings → Controller & Bluetooth Settings → Set Controller Menu Button**.
3. On the Bluetooth controller, press the button you want to use as **M** three
   times within eight seconds.
4. Choose **Test Controller Menu Button** and press it once to verify the mapping.

Use **Reset Controller Menu Button** in the same menu to clear the assignment.

## Music, video and playlists

<img src="artwork/media/walkman-controls.png" alt="ButterflyOS Walkman playback controls" width="260">

Copy music to `media/Music` and videos to `media/Videos` on the STORAGE partition.
After copying, press **Start → Game Settings → Update Gamelists**, then
choose **Yes**. Once the menu reloads, open **Media** to browse and play your
files.

- Play music from MP3, AAC/M4A, FLAC, Ogg, Opus, or WAV files.
- For video, start with **MP4 containing H.264 video and AAC audio at 480p or
  720p, 30 FPS**. The browser also recognizes containers including MKV, WebM,
  MOV and AVI. Playback depends on the codecs and encoding settings inside the
  file.
- In Media, press **X** on an audio track and choose **Add to Playlist**. Choose
  an existing playlist or create one. Use **Music Playlists** to play or edit
  your lists. Playlists reference your existing files.

## Updates and backups

Charge the battery to **at least 50%**, connect the charger, and leave room on
the OS card for both the download and the unpacked update. **3 GB free** is a
practical target for current builds. The updater checks the exact
requirement before downloading.

Open **System Settings → Update Channel** and select the channel specified in
the release notes. GitHub prereleases outside the Development feed are installed
from the flash image. When an update is available on your channel, choose
**Update ButterflyOS**, wait for verification, and
select **Restart to Apply Update**. Keep the charger and OS card in place until
installation finishes.

On RG DS+, use [Automatic Save Backup](docs/SAVE_BACKUPS.md) to keep versioned copies of
ordinary game saves on your other card. It is opt-in and needs two writable
cards. On the original RG DS, copy your saves to another device before flashing. Use the [Save State Manager](docs/SAVE_STATE_MANAGER.md) for emulator
states and [Bdex's own backup](docs/BDEX.md) for your Pokémon collection. See
the [Controller and Game Panel guide](docs/GAME_CONTROL_PANEL.md) for the
lower-screen controls.

## Troubleshooting

**Lower screen looks distorted after waking from lid sleep.** In one report,
parts of the lower screen looked unlit even after exiting the game. A full
shutdown and power-on restored the display. If this happens, save your progress
if possible, shut down normally, and turn the device back on. If it recurs,
include a phone photo, your ButterflyOS build, and what was running when you
closed the lid. An on-device screenshot may still look normal.

## Licenses and credits

See [Licenses and credits](docs/LICENSES_AND_CREDITS.md) for upstream credits,
component license notices, and release source information.

## Development

ButterflyOS is based on [ROCKNIX](https://github.com/ROCKNIX/distribution).
See the [original RG DS build notes](docs/RG_DS_ORIGINAL.md), [RG DS+ build guide](docs/FIRST_BUILD.md) and [development plan](docs/DEVELOPMENT_PLAN.md)
for source and hardware details.
