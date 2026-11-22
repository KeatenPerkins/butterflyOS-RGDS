# Web File Transfer

Connect the device to Wi-Fi first.

1. Open **Tools → Web File Transfer**.
2. Choose **Set or Change Root Password** and save a new device password. This updates the
   root account password immediately; use it for subsequent SSH connections too.
3. Enable **Web File Transfer**. The default password cannot enable this service.
4. Open the displayed **Web Address** on a computer or phone on the same network.
5. Choose Games, Second Game Card, BIOS, Music, Videos, Saves or All Storage.
   When asked, sign in as **root** with the device password you set.
6. Browse to the destination folder and use the upload control. Refresh the
   device's game list after adding games or media.

The same controls remain available under **Settings → Network Settings**.

The landing page uses port 80 and contains no private files. Browsing, downloads
and uploads use password authentication on port 8080. Transfers stream to the
card rather than buffering entire files in RAM; the server upload limit is 4 GiB.
The second-card shortcut requires a card mounted at the normal external-card
location. Music and Videos are under `media/` so they appear in the Media library. Saves can also be beside ROMs; All Storage exposes the
complete storage partition. This is the same transfer interface and Media folder layout used by the Flip.

Use on a trusted local network, and disable the switch when finished. The setting
persists across restarts. Changing the device password restarts an enabled
transfer service to apply the new credentials.

The live frontend compiled successfully. Isolated loopback tests on the device
verified rejection of anonymous/wrong-password access and byte-exact authenticated
upload/download. The production service's default-password refusal was also
checked. User testing of the switch, password editor and browser page remains.

## Tools shortcut

**Tools → Web File Transfer** opens a native controller/touch page with:

- **Set or Change Root Password** to choose the initial password or replace it.
- **Web File Transfer** to turn the server on or off. The switch reads the actual
  service status and reports a failed change instead of silently accepting it.
- **Web Address** and sign-in instructions for the browser on your computer/phone.

This uses the same controls, root account and persistent server setting as
Network Settings. There is no separate web account. Changing the password also
changes SSH login and applies new credentials to an enabled transfer service.
Closing the tool leaves the server in its selected state; turn it off explicitly
when finished. The factory/default password cannot enable file transfer.
