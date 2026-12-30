# Manage Tools on RG DS and RG DS+

Connect to Wi-Fi, select **Tools** and press **Y**. Wait for the catalog to refresh, then choose an app and confirm **Add Tool**. Return to Tools to open it. Use the same page to update or remove an app.

If the catalog cannot refresh, check your connection and the device clock. If an installed app is missing, refresh the game list in **Settings → Game Settings**. Removing an emulator update works differently from removing an app.

## Bdraw

Draw on the lower touchscreen and watch the full canvas on the upper screen. Choose **Pencil**, **Brush** or **Eraser** and adjust the size. Each tool remembers its own size during the session. Tap the rainbow button to choose a swatch or enter RGB values.

Try drawing a thick line with Brush, then switch to Pencil for fine details. **Undo** reverses a stroke. **Save** writes a PNG to `media/Drawings`, and **Load** reopens saved artwork. Removing Bdraw leaves your drawings in place.

## Bwitch

On the original RG DS, install Bwitch 0.1.1 or newer for native-size text. The RG DS+ keeps its existing layout.

Enter a Twitch channel name on the lower screen and choose **Watch**. Use **Save channel** to keep a local favorite under **Saved**. Public streams work without signing in.

For followed channels, choose **Account → Sign in with Twitch** and follow the instructions on your phone. Open **Following** to see live channels. Sign out under Account before lending the device.

The top display plays video. Use the lower display to set a maximum quality of 160p, 360p, 480p or 720p. Available choices depend on the stream. Changing the limit reconnects playback. Try 360p or 480p if the stream buffers.

## Btube

Btube opens the mobile YouTube site in Brave. Open **Tools → Y Add Tools**, choose **Btube** and confirm. Allow about 1 GiB of free space for installation. The browser is included in the download.

- Slide the stylus on the lower touchpad to move the pointer. Double-tap or press **Click** to select. Use the keyboard to search.
- Use **Full screen** for video and **Exit to games** to return to ButterflyOS.
- Hardware acceleration helps with H.264 video. If 720p stutters, try 480p or 360p. Playback depends on the stream and this integration is experimental.

**Sign-in is optional.** The browser profile stays on the SD card after you remove the tool. Other programs with the same system account or root access could read it. Sign out before sharing your handheld. Check Manage Tools regularly for browser security updates.

[Download Btube and its source](https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/tag/btools-btube-1.0.1)

## Emulator updates

| Games menu | Built into this image | Optional package at release |
| --- | --- | --- |
| Nintendo DS | BananaDS revision `5ecd2f7` | BananaDS – ButterflyOS Edition 1.0.0, revision `b735f96` |
| Nintendo 3DS | Butterfly3DS using Peel 0.2.3 | Butterfly3DS using Peel 0.3.4 |

1. Save in-game, then close the emulator. Save states can be version-specific.
2. In **Manage Tools**, choose the emulator marked **Update available** and confirm **Update**.
3. Launch your game from **Games** as usual. No extra shortcut appears in Tools. If you selected another emulator for that system or game, that choice still takes priority.
4. To revert, select the downloaded emulator in **Manage Tools** and choose **Use Built-In**. Your in-game saves and settings stay on the card. Launch the game again to use the bundled version.

The launcher checks the download before use. Missing or invalid files trigger the built-in fallback. If a verified update launches but a game performs poorly, switch back manually. 3DS compatibility varies by title. Bslap uses its own multiplayer backend.

See also the [Pokémon tools guide](POKEMON_TOOLS.md) and [M-button shortcuts](../README.md#m-button-hotkeys).
