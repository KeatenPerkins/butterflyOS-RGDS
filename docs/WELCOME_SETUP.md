# Welcome and setup

The RG DS Plus welcome screen uses the selected ButterflyOS menu theme, with a butterfly banner, readable setup choices, and the existing touch/controller navigation. It opens automatically until the user selects **Let's Play**. It remains available under **Settings → Welcome & Setup**.

The first version is an optional setup hub:

1. **Language & Time** opens System Settings for language and time zone, with password options under Security.
2. **Connect & Transfer** opens Network Settings for Wi-Fi, SSH enablement, and transfer services.
3. **Add Your Games** explains console directories, BIOS placement, refreshing the game list, and why Windows may only show the small boot partition.
4. **Know Your Controls** explains lower-screen touch/D-pad navigation, L1/R1 section switching, menu buttons, Search, and Options.

All configuration is performed by existing settings screens. The welcome screen does not enable networking, remote access, or change credentials automatically. Back leaves setup unfinished so it returns at the next frontend start. Let's Play records `butterflyos.welcome.completed=1` in the ordinary system configuration. Reopening the screen does not reset existing preferences.

This initial flow does not include a new account system, a device-name prompt, automatic RetroAchievements sign-in, or boot animations. New introduction strings are currently English; configuration screens retain the existing language support.

## Local qualification

- Check that first startup displays the welcome banner on the lower menu screen.
- Test touch, D-pad, A/B, and each of the four entries.
- Return from Network/System Settings to the setup screen.
- Check Let's Play returns to the home screen and remains completed across a restart.
- Open Welcome & Setup again from Settings without changing existing preferences.
- Verify normal menu touch and DraStic input still work.

## Initial verification — 2026-11-18

The frontend cross-build passed. The live test device loaded the welcome screen successfully; a lower-screen capture confirmed readable entries and corrected logo/text spacing. Capture: `../../benchmarks/welcome-20261118/welcome-bottom.png`. Touch/controller navigation, configuration changes, and completion persistence still require user qualification. No full image was rebuilt for this preview.
