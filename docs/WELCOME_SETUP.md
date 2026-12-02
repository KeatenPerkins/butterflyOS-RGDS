# Welcome and setup

The RG DS Plus setup wizard keeps ButterflyOS artwork, a welcome banner, and page progress on the top screen. The lower screen presents one task at a time, with touch/controller navigation and Back/Next buttons plus **Skip All**:

1. **Language** — choose an installed UI language or keep the default. Existing translated interface strings change for subsequent pages; new introduction text still needs translation.
2. **Time zone** — choose a region, then a country, then a nearby city from its much shorter alphabetical list. Country names and zone memberships come from the installed IANA country/time-zone tables. Once a country is selected, all its time zones are available, including those spanning more than one region. Common US zones have labels such as Chicago - Central Time. The current zone remains selected, UTC is available, and additional ocean/Antarctic zones remain under Other Regions / Oceans. The actual installed time-zone identifier is saved so daylight-saving rules remain automatic.
3. **Wi-Fi** — open the network picker, connect, and return to continue. Next allows offline setup; opening the picker enables the Wi-Fi radio.
4. **Device name** — choose the network hostname. Names use 1–63 letters, numbers, or hyphens, with a letter or number at each end.
5. **SSH password** — optionally set a new root password and choose whether SSH is enabled. SSH requires a custom password. Leaving the field empty keeps the current password. The password also applies to other root-authenticated services through the existing OS password utility.

6. **RetroAchievements** — optionally open the full settings menu, enter a username and password, and close it with **B** to verify the sign-in online. Leave both fields blank to skip sign-in.

The wizard opens automatically once, on the first frontend launch after a fresh installation. A device-specific first-boot hook creates `/storage/.config/butterflyos-welcome.pending` during initial storage setup, and the frontend consumes that marker before opening the wizard. Ordinary restarts and OS updates do not create it. Backing out also does not cause another automatic launch. Skip All on any page also marks setup complete and leaves unfinished fields unapplied; choices already saved on earlier pages stay in effect. The wizard can be reopened from **Settings → Welcome & Setup** after enabling Advanced Mode. Back returns to the previous page; Back on the first page exits without marking setup complete; it can be reopened manually. The completion flag is `butterflyos.welcome.completed=1` in the ordinary system configuration.

Language, time zone, and device name are applied and saved when Next is selected on their page. Wi-Fi changes happen when the user chooses to connect. Password and SSH changes apply when leaving the SSH page with Next. Completed earlier steps remain saved if setup is interrupted. Password input is masked; password and hostname errors keep the user on the current page. No shell command is assembled from the hostname or password, and password utility output is suppressed.

Normal settings and emulator menus remain on the lower screen. The dedicated upper-screen renderer belongs only to the active wizard, including while its keyboard or network picker is open. It stops when the wizard closes.

## Local qualification

- Check the top banner and lower-screen page layout, including keyboard and network popups.
- Test touch, D-pad, A/B, Next, Back, and Skip All across all six pages.
- Keep defaults through the flow and confirm completion persists across a frontend restart.
- Reopen setup and change the language/time zone, then verify the saved values.
- Test Wi-Fi connection, failed connection, retry, and offline continuation.
- Test invalid names, a valid unique name, blank password preservation, and RetroAchievements sign-in success and failure.
- With a deliberately chosen new password, verify a new SSH login succeeds. Existing SSH sessions need not reconnect automatically.
- Check normal menu touch, navigation, and BananaDS after leaving setup.

The earlier single-page hub was compiled and captured live on 2026-11-18. This guided flow supersedes that layout. Hardware qualification of the guided pages is recorded separately; building the frontend does not qualify every setup action.

The guided version cross-built successfully on 2026-11-18 and was loaded on the local test device. Captures confirmed the upper-screen banner, lower-screen language page, and the single Next/Back/Skip All button strip. Full page interaction, password changes, and completion persistence remain user qualification steps. Build log: `../../builds/guided-skip.log`.

The region/city picker cross-built successfully and was deployed to the local test device on 2026-11-18. Its patch reverse-check passed. User validation of region switching and saved selection is pending. Build log: `../../builds/timezone-regions.log`.

Country filtering cross-built and was deployed live on 2026-11-18. The device tables contain 247 country memberships; example lists contain 29 US zones, 23 Canadian zones, and one UK zone. All referenced zone files were present. Interactive country switching remains a user qualification step. Build log: `../../builds/timezone-countries.log`.

First-boot qualification for the next image: fresh flash shows setup once; Back, Skip All, or completion followed by a frontend restart does not auto-open it again; Settings still reopens it. Updating an already configured card must not create the pending marker.

The first-boot-only frontend guard and quirks package cross-built successfully on 2026-11-18; the executable device first-boot hook was verified in the installed package. Shell syntax and the complete welcome patch chain checks passed. Fresh-flash and update behavior still need validation with the next full test image. Build log: `../../builds/welcome-firstboot-only.log`.

### First-boot service environment correction

Fresh-image testing found that `userconfig.service` sources only `001-functions`; it does not initialize `QUIRK_DEVICE`. The first-boot hook dispatch now loads `002-autostart` when the device identity is missing. On the local test device, an empty-environment test reproduced the missing identity, resolved Anbernic RG DS Plus, and created the pending marker. Restarting the frontend consumed the marker and opened the wizard. The next rebuilt image still needs a complete fresh-boot retest.
